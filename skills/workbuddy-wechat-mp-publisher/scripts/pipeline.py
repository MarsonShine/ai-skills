"""编排：入参归一 → 校验 → 生成 → 排版 → 诊断 → 上传 → 草稿 → 回读。

这里只做编排，不做具体实现。所有路径在入口处就 resolve 成绝对路径，
管道内部不再依赖任何「当前目录」——原型的相对路径 bug 就出在这。
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from tempfile import NamedTemporaryFile

import images as images_mod
import llm
import profile as profile_mod
import render
import rewrite as rewrite_mod
import state
import voice
import wx


class PipelineError(Exception):
    def __init__(self, message: str, exit_code: int = 2, payload: dict | None = None):
        self.exit_code = exit_code
        self.payload = payload or {}
        super().__init__(message)


# ------------------------------------------------------------------ 输入
def resolve_images(items: list[str] | None) -> list[str]:
    """展开目录、校验存在性，全部转绝对路径。"""
    out: list[str] = []
    for it in items or []:
        p = Path(it).expanduser().resolve()
        if p.is_dir():
            for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp", "*.gif", "*.bmp"):
                out += [str(x) for x in sorted(p.glob(ext))]
        elif p.is_file():
            out.append(str(p))
        else:
            raise PipelineError(f"图片不存在：{it}")
    if not out:
        return []
    # 去重但不打乱顺序
    seen, uniq = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            uniq.append(x)
    return uniq


def read_text(text: str | None, text_file: str | None, post: str | None) -> str:
    if text:
        return text
    if text_file:
        p = Path(text_file).expanduser().resolve()
        if not p.is_file():
            raise PipelineError(f"文案文件不存在：{text_file}")
        return p.read_text(encoding="utf-8")
    if post:
        return load_post(post).get("text", "")
    raise PipelineError("缺少文案：用 --text 或 --text-file 给一段话")


def load_post(path: str | Path) -> dict:
    """批量模式：一个 post.json 带全部字段。路径相对 post.json 所在目录解析。"""
    p = Path(path).expanduser().resolve()
    if p.is_dir():
        p = p / "post.json"
    if not p.is_file():
        raise PipelineError(f"找不到 post.json：{p}")
    data = json.loads(p.read_text(encoding="utf-8"))
    base = p.parent
    imgs = []
    for it in data.get("images") or []:
        q = Path(it)
        imgs.append(str(q if q.is_absolute() else (base / q).resolve()))
    images_mod_list = resolve_images(imgs)
    return {
        **data,
        "images": images_mod_list,
        "text": data.get("text") or "",
        "_dir": str(base),
    }


# ------------------------------------------------------------------ 生成
def _guard(profile: dict, *fields) -> None:
    if any(profile_mod.contains_private(profile, value) for value in fields):
        raise PipelineError("文案或公开字段包含档案标记的隐私，请在本地修改后重试。")


def build(*, text: str, image_paths: list[str], scene: str | None,
          profile: dict, rewrite: bool) -> dict:
    _guard(profile, text)
    gen = llm.expand(text, image_paths, profile, scene, rewrite=rewrite)
    doc = {
        "title": gen["title"],
        "author": (profile.get("identity") or {}).get("name", ""),
        "blocks": gen["blocks"],
    }
    warnings = list(gen.get("warnings") or [])
    # 人格里配了落款就补上：这是「像本人写的」最廉价也最有效的一笔
    signature = (profile.get("identity") or {}).get("signature")
    if signature and not any(b.get("type") == "sign_off" for b in doc["blocks"]):
        doc["blocks"].append({"type": "sign_off", "signature": signature})
    _guard(profile, doc, gen["digest"])
    return {"doc": doc, "title": gen["title"], "digest": gen["digest"],
            "warnings": warnings, "source": gen.get("source", "heuristic"),
            "truncated": gen.get("truncated", False),
            "rewrite_failed": gen.get("rewrite_failed", False) or gen.get("truncated", False)}


def render_doc(doc: dict, scene: str | None) -> str:
    return render.render_html(doc, scene)


def _digest(data: dict) -> str:
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def _preview_inputs(workdir: str | Path, text: str, image_paths: list[str], scene: str | None,
                    profile: dict, quality: str, cover: str | None, rewrite: bool,
                    account: str | None, media_id: str | None, force_new: bool,
                    *, save_sources: bool) -> tuple[Path, dict[str, Path]]:
    if media_id and force_new:
        raise PipelineError("更新指定草稿和另建副本是两个操作，请选择一个。")
    root = Path(workdir).resolve()
    inputs = {
        "text": text, "images": image_paths, "scene": scene, "profile": profile,
        "quality": quality, "cover": cover, "rewrite": rewrite, "account": account,
        "target_draft": media_id if account else None, "force_new": force_new, "files": {},
    }
    sources: dict[str, Path] = {}
    for name in dict.fromkeys([*image_paths, *([cover] if cover else [])]):
        data = Path(name).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        asset = root / "sources" / (digest + Path(name).suffix.lower())
        if not asset.is_file() or hashlib.sha256(asset.read_bytes()).hexdigest() != digest:
            if not save_sources:
                raise PipelineError("确认时使用的图片快照已丢失或损坏，请重新预览。")
            asset.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=asset.parent, delete=False) as handle:
                handle.write(data)
            Path(handle.name).replace(asset)
        sources[name] = asset
        inputs["files"][name] = digest
    return root / "previews" / _digest(inputs)[:24], sources


def _preview_version(base: Path, doc: dict, title: str, digest: str, html: str) -> str:
    return _digest({"inputs": base.name, "doc": doc, "title": title, "digest": digest, "html": html})[:32]


def preview(*, text: str, image_paths: list[str], scene: str | None, profile: dict,
            quality: str, rewrite: bool, workdir: str | Path,
            do_voice: bool = True, max_rounds: int = 2, complete=None, cover: str | None = None,
            account: str | None = None, media_id: str | None = None, force_new: bool = False) -> dict:
    built = build(text=text, image_paths=image_paths, scene=scene,
                  profile=profile, rewrite=rewrite)
    doc = built["doc"]
    warnings = list(built["warnings"])

    diag = voice.diagnose(doc, profile, scene)
    rw = None
    if rewrite and do_voice and not built["rewrite_failed"] and diag["recommend"] == "rewrite":
        if complete is None and llm.available():
            complete = llm.complete
        if complete is not None:
            rw = rewrite_mod.run(doc, profile, complete, scene, max_rounds, initial_diagnosis=diag)
            doc = rw["doc"]
            diag = rw["after"]
        else:
            warnings.append(
                "检测到问题但未配置 LLM_API_KEY，无法做定点重写；已列出问题供人工修改"
            )

    _guard(profile, doc)
    cover = str(Path(cover).expanduser().resolve()) if cover else next(iter(image_paths), None)
    base, sources = _preview_inputs(workdir, text, image_paths, scene, profile, quality, cover,
                                    rewrite, account, media_id, force_new, save_sources=True)
    html = render_doc(doc, scene)
    version = _preview_version(base, doc, built["title"], built["digest"], html)
    vdir = base / version
    vdir.mkdir(parents=True, exist_ok=True)

    (vdir / "doc.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    (vdir / "content.html").write_text(html, encoding="utf-8")
    (vdir / "voice.json").write_text(
        json.dumps(diag, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    preview_doc = _swap_images(doc, {name: path.as_uri() for name, path in sources.items()})
    page = render.render_page(preview_doc, scene)
    preview_path = vdir / "preview.html"
    preview_path.write_text(page, encoding="utf-8")

    result = {
        "ok": True,
        "preview_path": str(preview_path),
        "workdir": str(vdir),
        "content_html": html,
        "content_len": len(html),
        "title": built["title"],
        "digest": built["digest"],
        "title_len": len(built["title"]),
        "fingerprint": version,
        "cover": str(sources[cover]) if cover else None,
        "force_new": force_new,
        "account": account,
        "target_draft": media_id,
        "source": built["source"],
        "voice": {
            "scores": diag["scores"],
            "recommend": diag["recommend"],
            "issue_count": len(diag["issues"]),
            "keep_count": len(diag["keep"]),
            "alarms": diag["positive"]["alarms"],
        },
        "rewrite": rw["summary"] if rw else None,
        "warnings": warnings,
        "doc": doc,
    }
    (vdir / "preview.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    return result


# ------------------------------------------------------------------ 发布
def draft(*, text: str, image_paths: list[str], scene: str | None, profile: dict,
          quality: str, rewrite: bool, workdir: str | Path, cover: str | None = None,
          force_new: bool = False, media_id: str | None = None,
          do_voice: bool = True, max_rounds: int = 2, complete=None,
          client: wx.WxClient | None = None, confirmed: str | None = None,
          account: str | None = None) -> dict:
    if not image_paths and not cover:
        raise PipelineError("写入草稿需要封面，请用 --cover 指定或提供一张正文图后重新预览。")
    cover = str(Path(cover).expanduser().resolve()) if cover else image_paths[0]
    if not account or not account.strip():
        raise PipelineError("请用 --account 指定作者确认的公众号，并使用该目标的预览版本。")
    if not confirmed:
        raise PipelineError("请传入目标账号下已经由作者确认的预览 fingerprint。")
    base, sources = _preview_inputs(workdir, text, image_paths, scene, profile, quality, cover,
                                    rewrite, account, media_id, force_new, save_sources=False)
    if not re.fullmatch(r"[0-9a-f]{32}", confirmed):
        raise PipelineError("无效的预览版本。")
    vdir = base / confirmed
    manifest = vdir / "preview.json"
    if not manifest.is_file():
        raise PipelineError("当前素材或参数与确认的预览不符，请重新预览。")
    pv = json.loads(manifest.read_text(encoding="utf-8"))
    html = render_doc(pv["doc"], scene)
    if _preview_version(base, pv["doc"], pv["title"], pv["digest"], html) != confirmed or html != pv["content_html"]:
        raise PipelineError("已确认的稿件或版式发生变化，请重新预览。")
    doc = pv["doc"]
    _guard(profile, doc, pv["title"], pv["digest"])
    warnings = list(pv["warnings"])

    client = client or wx.from_env()
    if client.appid != account:
        raise PipelineError("当前凭据的 AppID 与确认的目标账号不一致。")

    # 5. 幂等：同指纹复用，改稿走 update
    # 指纹必须与「上传结果」无关：微信每次上传可能返回不同 URL，
    # 用它算指纹会让同一篇稿子每次都算新稿，草稿箱里堆一串重复。
    # 所以用本地渲染结果 + 本地图片内容摘要。
    img_ids = [hashlib.md5(sources[p].read_bytes()).hexdigest()[:8] for p in image_paths]
    legacy_fp = state.fingerprint(pv["title"], pv["content_html"], img_ids)
    fp = f"{client.appid}:new:{confirmed}" if force_new else f"{client.appid}:{legacy_fp}"
    existing = state.lookup(workdir, fp)
    if existing and existing.get("version") == confirmed and (not media_id or existing["media_id"] == media_id):
        return _draft_result(pv, client, existing["media_id"], existing["submitted"],
                             existing["quality"], existing["warnings"], reused=True,
                             cover_quality=existing.get("cover_quality"))
    if existing and not (media_id or force_new):
        raise PipelineError("同内容已有关联草稿。请核对后带 --media-id 更新，或用 --force-new 另建副本，均需重新预览。")
    if not (existing or media_id or force_new):
        legacy = state.lookup(workdir, legacy_fp)
        if legacy:
            # The old ledger did not record the owning account. Verify the ID on this account first.
            try:
                remote_items = client.get_draft(legacy["media_id"]).get("news_item") or []
            except wx.WxError as error:
                if error.code != 40007:
                    raise
                remote_items = []
            if remote_items:
                old = remote_items[0]
                same_text = _ArticleContent(old.get("content", "")).text == _ArticleContent(html).text
                if old.get("title") != pv["title"] or not same_text:
                    raise PipelineError("旧草稿内容已经变化。请核对后明确要更新的草稿或新建操作。")
                # Title and text identify a candidate only. The approved inputs did not include its ID.
                return {"ok": False, "status": "legacy_candidate", "media_id": legacy["media_id"],
                        "reused": True, "written": False, "checks": {"verified": False},
                        "next": "旧账本找到同标题和正文的草稿。请核对后带 --media-id 重新预览并确认更新。"}

    # 1. 图片预处理 + 上传，得到 CDN URL
    quality_report = []
    mapping: dict[str, str] = {}
    upload_dir = vdir / "upload"
    prepared = {}
    for p in image_paths:
        prep = images_mod.prepare(sources[p], quality, upload_dir / "body")
        prep["src"] = p
        quality_report.append(_quality_record(prep))
        if not prep.get("ok"):
            raise PipelineError(
                prep.get("reason", "图片处理失败"),
                exit_code=7,
                payload={"ok": False, "quality": quality_report, "blocked": prep.get("src")},
            )
        prepared[p] = prep["out"]
    cover_prep = images_mod.prepare(sources[cover], quality,
                                    upload_dir / "cover", limit=images_mod.COVER_LIMIT)
    cover_prep["src"] = cover
    cover_quality = _quality_record(cover_prep)
    if not cover_prep.get("ok"):
        raise PipelineError(cover_prep.get("reason", "封面处理失败"), exit_code=7,
                            payload={"ok": False, "quality": quality_report, "cover_quality": cover_quality})

    for q in quality_report:
        p = q["src"]
        url = client.upload_body_image(prepared[p])
        q["cdn_url"] = mapping[p] = url
    doc_cdn = _swap_images(doc, mapping)
    html = render_doc(doc_cdn, scene)
    thumb = client.upload_cover(cover_prep["out"])
    cover_quality["cdn_url"] = thumb.get("url")

    # 4. 组装 article
    article = {
        "title": pv["title"],
        "author": (profile.get("identity") or {}).get("name", "")[: wx.AUTHOR_MAX],
        "digest": pv["digest"][: wx.DIGEST_MAX],
        "content": html,
        "content_source_url": "",
        "thumb_media_id": thumb["media_id"],
        "need_open_comment": 0,
        "only_fans_can_comment": 0,
    }
    warns = wx.validate_article(article)
    blocking = [w for w in warns if "必须" in w or "会被拒" in w or "会失败" in w]
    if blocking:
        raise PipelineError("提交前校验未通过：" + "；".join(blocking), exit_code=2,
                            payload={"ok": False, "warnings": warns})

    reused = False
    if media_id:
        client.update_draft(media_id, article)
        mid = media_id
    else:
        mid = client.add_draft(article)
    state.record(workdir, fp, mid, title=pv["title"], version=confirmed,
                 submitted=article, quality=quality_report, cover_quality=cover_quality, warnings=warnings + warns)
    return _draft_result(pv, client, mid, article, quality_report, warnings + warns,
                         reused=reused, cover_quality=cover_quality)


def _quality_record(prep: dict) -> dict:
    return {key: prep.get(key) for key in (
        "src", "src_px", "src_bytes", "out_px", "out_bytes", "quality", "action", "reason",
        "local_pixel_equal", "prepared_digest", "lossless"
    )}


def _remote_quality(record: dict | None) -> dict:
    q = record or {}
    local = q.get("local_pixel_equal")
    if q.get("cdn_url") and q.get("prepared_digest"):
        v = images_mod.verify_remote(q["cdn_url"], q["out_px"], q["out_bytes"],
                                     prepared_digest=q["prepared_digest"])
    else:
        v = {"reason": "缺少远端地址或预处理像素摘要，无法核验"}
    remote = v.get("lossless")
    equal = False if False in (local, remote) else True if local and remote else None
    return {**q, "cdn_px": v.get("cdn_px"), "cdn_bytes": v.get("cdn_bytes"),
            "local_pixel_equal": local, "remote_pixel_equal": remote,
            "lossless": equal, "loss_reason": v["reason"] or q.get("reason", "")}


def _draft_result(pv: dict, client: wx.WxClient, mid: str, article: dict,
                  quality_report: list[dict], warnings: list, *, reused: bool, cover_quality: dict | None) -> dict:

    # 6. 回读校验：草稿里必须真的是我们提交的东西
    checks = _verify_draft(client, mid, article)

    remote = [_remote_quality(q) for q in quality_report]
    verified = all(value is not False for value in checks.values())

    return {
        "ok": verified,
        "media_id": mid,
        "reused": reused,
        "title": pv["title"],
        "digest": pv["digest"],
        "preview_path": pv["preview_path"],
        "workdir": pv["workdir"],
        "checks": checks,
        "quality": remote,
        "cover_quality": _remote_quality(cover_quality),
        "voice": pv["voice"],
        "warnings": warnings,
        "next": ("到公众号后台核对后由作者手动发表。" if verified else
                 "回读未通过，请按原编号核对，勿重复新建。"),
    }


class _ArticleContent(HTMLParser):
    def __init__(self, html: str):
        super().__init__()
        self.images: list[str] = []
        self._chunks: list[list[str]] = [[]]
        self.feed(html)
        self.close()
        segments = ["".join(parts) for parts in self._chunks]
        self.text = " ".join("".join(segments).split())
        self.text_between_images = [" ".join(segment.split()) for segment in segments]

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            attributes = dict(attrs)
            self.images.append(attributes.get("data-src") or attributes.get("src") or "")
            self._chunks.append([])

    def handle_data(self, data):
        if data.strip():
            self._chunks[-1].append(data)


def _verify_draft(client: wx.WxClient, media_id: str, article: dict) -> dict:
    """Compare the submitted article with the content returned by WeChat after markup normalization."""
    try:
        data = client.get_draft(media_id)
    except wx.WxError as e:
        return {"readback": False, "error": e.payload()}
    except OSError as e:
        # Requests transport exceptions can contain the access token in the request URL.
        return {"readback": False, "error": f"草稿回读请求失败（{type(e).__name__}）"}
    items = data.get("news_item") or []
    if not items:
        return {"readback": False, "error": "草稿回读为空"}
    it = items[0]
    content = it.get("content") or ""
    expected = _ArticleContent(article["content"])
    actual = _ArticleContent(content)
    return {
        "readback": True,
        "title_match": it.get("title") == article["title"],
        "cover_match": it.get("thumb_media_id") == article["thumb_media_id"],
        "text_match": actual.text == expected.text,
        "content_order_match": (actual.images == expected.images
                                and actual.text_between_images == expected.text_between_images),
        "blocks_present": "<section" in content,
        "content_len_remote": len(content),
        "content_len_local": len(article["content"]),
        "images_expected": len(expected.images),
        "images_on_cdn": sum((Counter(expected.images) & Counter(actual.images)).values()),
        "all_images_in_content": expected.images == actual.images,
    }


def status(media_id: str, client: wx.WxClient | None = None) -> dict:
    client = client or wx.from_env()
    data = client.get_draft(media_id)
    items = data.get("news_item") or []
    if not items:
        raise PipelineError("草稿不存在或已被删除", exit_code=5)
    it = items[0]
    content = it.get("content") or ""
    return {
        "ok": True,
        "media_id": media_id,
        "title": it.get("title", ""),
        "digest": it.get("digest", ""),
        "author": it.get("author", ""),
        "images_on_cdn": len(re.findall(r"mmbiz\.qpic\.cn", content)),
        "block_count": content.count("<section"),
        "content_len": len(content),
        "update_time": it.get("update_time"),
    }


# ------------------------------------------------------------------ 工具
def _swap_images(doc: dict, mapping: dict) -> dict:
    d = copy.deepcopy(doc)
    for b in d.get("blocks") or []:
        t = (b.get("type") or "").lower()
        if t in ("image", "photo_polaroid", "compare_pair"):
            for key in ("src", "a", "b"):
                if b.get(key) in mapping:
                    b[key] = mapping[b[key]]
        elif t == "images":
            b["srcs"] = [mapping.get(s, s) for s in (b.get("srcs") or [])]
    return d
