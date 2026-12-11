"""Replay fixed model responses against two versions of WorkBuddy's rewrite.run."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from unittest import mock


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = Path("skills/workbuddy-wechat-mp-publisher/scripts")
MODULES = ("llm.py", "profile.py", "rewrite.py", "voice.py")
ORIGINAL = "我们要把抓手和闭环讲清楚。"
REPLACEMENT = "我们把刚才的事讲清楚。"
CASES = {
    # Original sentence, model content, finish_reason, expected final sentence.
    "complete_edit": (ORIGINAL, REPLACEMENT, "stop", REPLACEMENT),
    "truncated_edit": (ORIGINAL, REPLACEMENT, "length", ORIGINAL),
    "explicit_keep": (ORIGINAL, '{"keep": true, "reason": "保留原话"}', "stop", ORIGINAL),
    "no_target": ("我把灯关上了。", "", "stop", "我把灯关上了。"),
}


def exercise(source_dir):
    sys.path.insert(0, str(source_dir))
    import llm
    import rewrite
    import voice

    results = {}
    for name, (original, reply, finish, expected) in CASES.items():
        doc = {"blocks": [{"type": "p", "text": original}]}
        with mock.patch.dict(os.environ, {"LLM_API_KEY": "offline"}, clear=True), \
             mock.patch.object(llm, "requests") as transport, \
             mock.patch.object(voice, "diagnose", wraps=voice.diagnose) as diagnose:
            transport.post.return_value.status_code = 200
            transport.post.return_value.json.return_value = {
                "choices": [{"message": {"content": reply}, "finish_reason": finish}]
            }
            result = rewrite.run(doc, {}, llm.complete)
            results[name] = {
                "output": result["doc"]["blocks"][0]["text"],
                "outcome_pass": result["doc"] == {"blocks": [{"type": "p", "text": expected}]},
                "diagnostic_calls": diagnose.call_count,
                "simulated_model_calls": transport.post.call_count,
            }
    return results


def run_version(commit=None):
    with tempfile.TemporaryDirectory() as directory:
        hashes = {}
        for name in MODULES:
            path = SCRIPTS / name
            source = (ROOT / path).read_bytes() if commit is None else subprocess.check_output(
                ["git", "show", f"{commit}:{path.as_posix()}"], cwd=ROOT
            )
            source = source.replace(b"\r\n", b"\n")
            (Path(directory) / name).write_bytes(source)
            hashes[name] = hashlib.sha256(source).hexdigest()
        raw = subprocess.check_output(
            [sys.executable, "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()), "--worker", directory]
        )
    return {"revision": commit or "working-tree", "sha256_lf": hashes, "cases": json.loads(raw)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", default="a09b8ec")
    parser.add_argument("--output", type=Path, help="Save the UTF-8 JSON report (default: stdout).")
    parser.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(exercise(args.worker)))
        return

    commit = subprocess.check_output(
        ["git", "rev-parse", "--verify", args.baseline + "^{commit}"], cwd=ROOT, text=True
    ).strip()
    report = {
        "scope": "rewrite.run, one paragraph per case, default max_rounds and empty profile",
        "method": "Each version runs in a fresh Python process. The HTTP transport returns fixed replies. Only exact returned document equality determines outcome_pass.",
        "limits": "Four selected deterministic regressions, one run each. No live model, author judgement, timing, token usage or billing measurements.",
        "python": sys.version.split()[0],
        "platform": f"{platform.system()} {platform.machine()}",
        "fixture_fields": ["original_sentence", "model_content", "finish_reason", "expected_sentence"],
        "fixtures": CASES,
        "baseline": run_version(commit),
        "candidate": run_version(),
    }
    content = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(content, encoding="utf-8", newline="\n")
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
