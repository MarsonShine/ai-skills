"""Replay two WorkBuddy failure mechanisms locally against Git and a working tree."""
import argparse
import contextlib
from email.parser import BytesParser
from email.policy import default
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from time import perf_counter_ns
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCRIPTS = Path("skills/workbuddy-wechat-mp-publisher/scripts")
BASE = "fa10a423b8b011b32462eda92ceb1bfe36a53f94"
ORIGINAL = "我们要把抓手和闭环讲清楚。"
REVISED = "我们把刚才的事讲清楚。"
MODEL_CASES = ["preview-503", "voice-bad-json", "preview-success", "preview-truncated", "preview-default"]
WECHAT_CASES = ["body-expired", "cover-expired", "body-first-success", "body-still-expired", "json-expired"]


def answer(content, finish="stop"):
    return {"choices": [{"message": {"content": content}, "finish_reason": finish}]}


def model_case(name, root):
    import llm
    import wx_publish

    def respond(url, **kwargs):
        prompt = kwargs["json"]["messages"][-1]["content"]
        response = mock.Mock(status_code=200)
        if "结构化数据" not in prompt:
            response.json.return_value = answer(REVISED)
        elif name == "preview-503":
            response.status_code, response.text = 503, "offline busy"
        elif name == "voice-bad-json":
            response.json.return_value = answer("invalid-json")
        else:
            article = {"blocks": [{"type": "p", "text": ORIGINAL}]}
            response.json.return_value = answer(json.dumps(article), "length" if name == "preview-truncated" else "stop")
        return response

    voice = name.startswith("voice")
    args = ["voice" if voice else "preview", "--text", ORIGINAL, "--scene", "daily", "--workdir", str(root)]
    if name != "preview-default":
        args.append("--rewrite")
    out = io.StringIO()
    with mock.patch.dict(os.environ, {"LLM_API_KEY": "fixture", "LLM_MODEL": "fixture"}, clear=True), \
         mock.patch.object(wx_publish.profile_mod, "find", return_value=(None, None)), \
         mock.patch.object(llm.requests, "post", side_effect=respond) as post, contextlib.redirect_stdout(out):
        start = perf_counter_ns()
        code = wx_publish.main(args)
        wall = perf_counter_ns() - start
    data = json.loads(out.getvalue())
    expected = 2 if name == "preview-success" else 0 if name == "preview-default" else 1
    if voice:
        kept = data.get("recommend") == "rewrite" and not data.get("changes")
    else:
        preview = Path(data["preview_path"]).read_text(encoding="utf-8")
        # Read the rendered body; the page title may still contain the input.
        kept = (REVISED if name == "preview-success" else ORIGINAL) in data["content_html"] and bool(preview)
    warning = " ".join(data.get("warnings", []))
    note = {"preview-503": "503", "voice-bad-json": "JSON", "preview-truncated": "截断"}.get(name, "")
    return dict(passed=code == 0 and kept and note in warning and post.call_count == expected,
                delivered_expected_content=kept, warnings=data.get("warnings", []), model_requests=post.call_count,
                wechat_requests=0, wall_ms=wall / 1e6, api_usage=None)


def wechat_case(name, root):
    from PIL import Image
    import requests
    import wx

    image = root / "fixture.png"
    Image.new("RGB", (20, 20), "red").save(image)
    source = image.read_bytes()
    payload = {"title": "测试草稿", "content": "正文"}
    bodies, articles = [], []
    json_case = name == "json-expired"
    cover = name == "cover-expired"

    def respond(url, **kwargs):
        prepared = requests.Request("POST", url, files=kwargs["files"], json=kwargs["json"]).prepare()
        if json_case:
            articles.append(json.loads(prepared.body)["articles"][0])
        else:
            headers = ("Content-Type: " + prepared.headers["Content-Type"] + "\r\n\r\n").encode("ascii")
            multipart = BytesParser(policy=default).parsebytes(headers + prepared.body)
            bodies.append(next(multipart.iter_parts()).get_payload(decode=True))
        if name == "body-still-expired" or (name != "body-first-success" and len(articles) + len(bodies) == 1):
            result = {"errcode": 42001 if cover else 40001, "errmsg": "fixture expired"}
        elif bodies and bodies[-1] != source:
            result = {"errcode": 41005, "errmsg": "fixture missing media"}
        else:
            result = {"url": "body-url", "media_id": "fixture-id"}
        return mock.Mock(json=lambda: result)

    client = wx.WxClient("fixture", "fixture", root / "cache")
    with mock.patch.object(client, "token", return_value="fixture") as token, \
         mock.patch.object(wx.requests, "post", side_effect=respond) as post:
        start = perf_counter_ns()
        try:
            if json_case:
                result = client.add_draft(payload)
            elif cover:
                result = client.upload_cover(image)["media_id"]
            else:
                result = client.upload_body_image(image)
        except wx.WxError as exc:
            result = exc.code
        wall = perf_counter_ns() - start
    expected = 40001 if name == "body-still-expired" else "fixture-id" if json_case or cover else "body-url"
    attempts = 1 if name == "body-first-success" else 2
    refreshes = sum(call.kwargs.get("force", False) for call in token.call_args_list)
    passed = (result == expected and post.call_count == attempts and refreshes == attempts - 1
              and all(data == source for data in bodies) and all(a == payload for a in articles))
    return dict(passed=passed, result=result, model_requests=0, wechat_requests=post.call_count,
                token_refreshes=refreshes, media_bytes=[len(b) for b in bodies], media_exact=[b == source for b in bodies],
                wall_ms=wall / 1e6, api_usage=None)


def exercise(directory):
    sys.path.insert(0, str(directory))
    output = {}
    for name in MODEL_CASES + WECHAT_CASES:
        with tempfile.TemporaryDirectory() as root:
            output[name] = (model_case if name in MODEL_CASES else wechat_case)(name, Path(root))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--baseline-only", action="store_true")
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(exercise(args.worker), ensure_ascii=False))
        return
    files = sorted((ROOT / SCRIPTS).glob("*.py"))
    result = {"baseline": BASE, "python": sys.version.split()[0], "platform": platform.system(), "sha256_lf": {}, "runs": []}
    with tempfile.TemporaryDirectory() as temp:
        for side in ["old", "new"]:
            dest = Path(temp) / side
            dest.mkdir()
            hashes = {}
            for file in files:
                data = (file.read_bytes() if side == "new" else subprocess.check_output(
                    ["git", "show", f"{BASE}:{(SCRIPTS / file.name).as_posix()}"], cwd=ROOT)).replace(b"\r\n", b"\n")
                (dest / file.name).write_bytes(data)
                hashes[file.name] = hashlib.sha256(data).hexdigest()
            result["sha256_lf"][side] = hashes
        order = ["old"] if args.baseline_only else ["old", "new", "new", "old"]
        for index, side in enumerate(order):
            raw = subprocess.check_output([sys.executable, "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()),
                                           "--worker", str(Path(temp) / side)])
            result["runs"].append({"round": index // 2 + 1, "side": side, "cases": json.loads(raw)})
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.write_text(rendered, encoding="utf-8")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
