"""Compare decoded pixels at both boundaries, independently of file size and encoding."""

from __future__ import annotations

import hashlib
import io
from pathlib import Path

from PIL import Image

BODY_LIMIT = 1_048_576       # media/uploadimg 单图上限 1MB
COVER_LIMIT = 10_485_760     # material/add_material 上限 10MB
PNG_MAX_H = 29999            # 超过直接上传失败
JPEG_MAX_H = 16383
JPEG_MAX_W = 1280            # 有损区间；不写死为硬阈值，只作目标宽

QUALITIES = ("lossless", "high", "balanced", "small")


def _fmt_bytes(n: int) -> str:
    return f"{n / 1024:.0f}K" if n < 1024 * 1024 else f"{n / 1048576:.1f}M"


def inspect(path: str | Path) -> dict:
    p = Path(path)
    with Image.open(p) as im:
        w, h = im.size
        return {
            "src": str(p),
            "format": (im.format or "").upper(),
            "mode": im.mode,
            "px": f"{w}x{h}",
            "width": w,
            "height": h,
            "bytes": p.stat().st_size,
            "has_alpha": im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info),
        }


def _encode(im: Image.Image, fmt: str, quality: int | None) -> bytes:
    buf = io.BytesIO()
    if fmt == "PNG":
        im.save(buf, "PNG", optimize=True, compress_level=9)
    else:
        im.convert("RGB").save(buf, "JPEG", quality=quality or 90, optimize=True, progressive=True)
    return buf.getvalue()


def pixel_digest(im: Image.Image) -> str | None:
    """Hash decoded, single-frame RGBA pixels, including geometry and transparency."""
    if getattr(im, "is_animated", False) or im.mode not in ("1", "L", "LA", "P", "RGB", "RGBA"):
        return None
    digest = hashlib.sha256(f"{im.width}x{im.height}:".encode())
    digest.update(im.convert("RGBA").tobytes())
    return digest.hexdigest()


def _png_lossless_shrink(data: bytes) -> tuple[bytes, str] | None:
    with Image.open(io.BytesIO(data)) as im:
        if getattr(im, "is_animated", False) or not pixel_digest(im):
            return None
        shrunk = _encode(im, "PNG", None)
    if len(shrunk) < len(data):
        return shrunk, "PNG 重新压缩"
    return None


def prepare(path: str | Path, quality: str = "balanced", out_dir: str | Path | None = None,
            limit: int = BODY_LIMIT) -> dict:
    result = _prepare(path, quality, out_dir, limit)
    if result["ok"]:
        with Image.open(path) as source:
            before = pixel_digest(source)
        if Path(path) == Path(result["out"]):
            after = before
        else:
            with Image.open(result["out"]) as prepared:
                after = pixel_digest(prepared)
        equal = before == after if before and after else None
        result.update(local_pixel_equal=equal, prepared_digest=after, lossless=equal)
        if quality == "lossless" and result["action"] != "keep" and equal is not True:
            result.update(ok=False, action="blocked", reason="无法证明预处理后像素一致，请换图或确认改档。")
    return result


def _prepare(path: str | Path, quality: str, out_dir: str | Path | None, limit: int) -> dict:
    quality = quality if quality in QUALITIES else "balanced"
    info = inspect(path)
    src = Path(info["src"])
    out_dir = Path(out_dir) if out_dir else src.parent / ".wechat-mp"
    out_dir.mkdir(parents=True, exist_ok=True)

    w, h = info["width"], info["height"]
    fmt = info["format"] or "JPEG"
    result = {
        "src": str(src),
        "src_px": info["px"],
        "src_bytes": info["bytes"],
        "src_bytes_text": _fmt_bytes(info["bytes"]),
        "format_in": fmt,
        "quality": quality,
        "lossless": True,
        "action": "keep",
        "out": str(src),
        "out_px": info["px"],
        "out_bytes": info["bytes"],
        "reason": "",
        "ok": True,
    }

    # 高度硬上限：任何档位都救不了，只能缩
    if (fmt == "PNG" and h > PNG_MAX_H) or (fmt != "PNG" and h > JPEG_MAX_H):
        cap = PNG_MAX_H if fmt == "PNG" else JPEG_MAX_H
        result.update(ok=False, action="reject", lossless=False,
                      reason=f"高 {h}px 超过微信上限 {cap}px，必须缩小尺寸才能上传")

    # ---------- lossless：不缩、不降质
    if quality == "lossless" and result["ok"]:
        if info["bytes"] <= limit:
            return result
        data = src.read_bytes()
        if fmt == "PNG":
            shrunk = _png_lossless_shrink(data)
            if shrunk and len(shrunk[0]) <= limit:
                out = out_dir / f"{_stem(src)}.png"
                out.write_bytes(shrunk[0])
                return _finish(result, out, shrunk[1], lossless=True)
            result.update(
                ok=False, action="blocked", lossless=False,
                reason=(
                    f"PNG 原图 {_fmt_bytes(info['bytes'])} 未能无损压到 {_fmt_bytes(limit)} 以内。"
                    "请从三选一：①缩到 1280 宽（会降尺寸）②改 high 档（会重编码）③换小图"
                ),
            )
            return result
        # JPEG 无法在不损失画质的前提下变小
        result.update(
            ok=False, action="blocked", lossless=False,
            reason=(
                f"{fmt} 原图 {_fmt_bytes(info['bytes'])} 超过 {_fmt_bytes(limit)}，本档不降质。"
                "请在「缩尺寸 / 换 high 档 / 换图」中选一个"
            ),
        )
        return result

    if not result["ok"]:
        return result

    # 已经够小就别动它。把一张 200KB 的图重编码一遍不会让读者看得更清楚，
    # 只会让文字边缘和线条变脏。判据是 1MB 硬上限，不是某个宽度阈值。
    if info["bytes"] <= limit and quality != "small":
        result["reason"] = f"原图 {_fmt_bytes(info['bytes'])} 已在 {_fmt_bytes(limit)} 以内，保留原文件"
        return result

    # PNG 优先走无损瘦身：图表、截图、设计稿的价值全在文字和线条上，
    # 直接转 JPEG 会把它们毁掉。
    if fmt == "PNG" and quality != "small":
        shrunk = _png_lossless_shrink(src.read_bytes())
        if shrunk and len(shrunk[0]) <= limit:
            out = out_dir / f"{_stem(src)}.png"
            out.write_bytes(shrunk[0])
            return _finish(result, out, shrunk[1], lossless=True)

    with Image.open(src) as im:
        im = im.convert("RGBA") if info["has_alpha"] else im.convert("RGB")
        cur_w, cur_h = im.size

        if quality == "small":
            target_w, q = min(900, cur_w), 70
        elif quality == "high":
            target_w, q = min(JPEG_MAX_W, cur_w), 92
        else:  # balanced
            target_w, q = min(JPEG_MAX_W, cur_w), 95

        if target_w < cur_w:
            cur_h = round(cur_h * target_w / cur_w)
            im = im.resize((target_w, cur_h), Image.LANCZOS)

        # 尺寸定下来之后再谈质量：顺序反了，细节在第一步就没了
        if quality == "balanced":
            lo, hi, best = 55, 95, None
            while lo <= hi:
                mid = (lo + hi) // 2
                data = _encode(im, "JPEG", mid)
                if len(data) <= limit:
                    best = (mid, data)
                    lo = mid + 1
                else:
                    hi = mid - 1
            if best is None:
                while cur_w > 600:
                    cur_w = round(cur_w * 0.9)
                    cur_h = round(cur_h * 0.9)
                    im = im.resize((cur_w, cur_h), Image.LANCZOS)
                    data = _encode(im, "JPEG", 72)
                    if len(data) <= limit:
                        best = (72, data)
                        break
            if best is None:
                result.update(ok=False, action="blocked", lossless=False,
                              reason=f"缩小后仍超过 {_fmt_bytes(limit)}，请换图")
                return result
            q, data = best
        else:
            data = _encode(im, "JPEG", q)
            tries = 0
            while len(data) > limit and q > 60 and tries < 5:
                q -= 5
                tries += 1
                data = _encode(im, "JPEG", q)
            if len(data) > limit:
                result.update(ok=False, action="blocked", lossless=False,
                              reason=f"{quality} 档压到质量 {q} 仍超过 {_fmt_bytes(limit)}，请换图或改档")
                return result

    out = out_dir / f"{_stem(src)}-{quality}.jpg"
    out.write_bytes(data)
    result.update(out=str(out), out_bytes=len(data),
                  out_bytes_text=_fmt_bytes(len(data)),
                  out_px=f"{im.size[0]}x{im.size[1]}",
                  lossless=False,
                  action="resize+reencode" if target_w < w else "reencode")
    why = "small 档强制压缩" if quality == "small" else f"原图超过 {_fmt_bytes(limit)}"
    result["reason"] = (
        f"缩到 {im.size[0]}x{im.size[1]}、质量 {q}，转 JPEG（{why}）"
        if target_w < w
        else f"质量 {q} 重编码（{why}）"
    )
    return result


def _finish(result: dict, out: Path, reason: str, lossless: bool) -> dict:
    result.update(
        out=str(out),
        out_bytes=out.stat().st_size,
        out_bytes_text=_fmt_bytes(out.stat().st_size),
        action="lossless_shrink",
        lossless=lossless,
        reason=reason,
        ok=True,
    )
    return result


def _stem(p: Path) -> str:
    return hashlib.md5(str(p).encode()).hexdigest()[:10]


def verify_remote(url: str, src_px: str, src_bytes: int, timeout: int = 30, *,
                  prepared_digest: str | None = None) -> dict:
    """Compare a retrieved image to the prepared pixels. Unknown evidence stays unknown."""
    out = {
        "src_px": src_px,
        "cdn_px": "",
        "src_bytes": src_bytes,
        "cdn_bytes": 0,
        "lossless": None,
        "reason": "",
    }
    try:
        import requests

        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        out["cdn_bytes"] = len(r.content)
        with Image.open(io.BytesIO(r.content)) as im:
            cdn_px = f"{im.size[0]}x{im.size[1]}"
            out["cdn_px"] = cdn_px
            remote_digest = pixel_digest(im)
        if prepared_digest and remote_digest:
            out["lossless"] = remote_digest == prepared_digest
            if not out["lossless"]:
                out["reason"] = "上传前后解码像素或尺寸不同"
        else:
            out["reason"] = "缺少可比较的像素摘要，远端结果未知"
    except Exception as e:
        out["reason"] = f"回读失败（{type(e).__name__}），远端结果未知"
    return out


def qc(paths: list[str], quality: str = "balanced", limit: int = BODY_LIMIT) -> dict:
    """不上传的预演：告诉你每张图会发生什么。"""
    items = []
    for p in paths:
        try:
            items.append(prepare(p, quality, out_dir=None, limit=limit))
        except Exception as e:
            items.append({"src": p, "ok": False, "reason": f"读取失败：{e}"})
    blocked = [i for i in items if not i.get("ok")]
    return {
        "ok": not blocked,
        "quality": quality,
        "count": len(items),
        "items": items,
        "blocked": len(blocked),
        "note": "这是本地预演。上传后分别核对本地与远端像素，未知不能认定无损。",
    }
