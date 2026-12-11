"""Compare both capture implementations offline against controlled CLI events."""

import hashlib
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
from time import perf_counter_ns
from types import ModuleType
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1] / "six-skill-comparison"
ROOT = BENCH.parents[1]
BASELINE = "fa10a423b8b011b32462eda92ceb1bfe36a53f94"
sys.path.insert(0, str(BENCH))
import run


def main():
    path = BENCH / "run.py"
    source = subprocess.check_output(["git", "show", f"{BASELINE}:{path.relative_to(ROOT).as_posix()}"], cwd=ROOT)
    old = ModuleType("original_runner")
    old.__file__ = str(path)
    exec(compile(source, str(path), "exec"), old.__dict__)
    plan = json.loads((BENCH / "runs/initial/plan.json").read_text(encoding="utf-8"))
    case = next(c for c in plan["cases"] if c["id"] == "impl-team-limit")
    code = "def lookup():\n    return 1"
    prose = "我会用随附的技能实现函数。"
    mixed = prose + "\n\n" + code
    multiline = code + "\n\n# 空行也是正文的一部分。"
    fixtures = [
        ("final-only", [code], code), ("separate-update", [prose, code], code),
        ("prose-in-final", [mixed], mixed),
        ("two-updates", [prose, "第二条进度", multiline], multiline),
        ("missing-final", [prose], None),
    ]
    results = []
    for name, messages, final in fixtures:
        events = [{"type": "item.completed", "item": {"type": "agent_message", "text": m}} for m in messages]
        events.append({"type": "turn.completed", "usage": {}})
        raw = "\n".join(json.dumps(event) for event in events).encode()

        def fixture_cli(args, **kwargs):
            if "--output-last-message" in args and final is not None:
                output = Path(args[args.index("--output-last-message") + 1])
                output.write_text(final, encoding="utf-8")
            return subprocess.CompletedProcess(args, 0, raw, b"")

        outcome = {"fixture": name, "messages": messages, "cli_final": final}
        times = {"old": [], "new": []}
        for n in range(20):
            sides = [("old", old), ("new", run)]
            for label, runner in (sides if n % 2 == 0 else reversed(sides)):
                with patch.object(runner.subprocess, "run", side_effect=fixture_cli):
                    started = perf_counter_ns()
                    row = runner.execute("fixture-cli", plan, case, "candidate", 1, 1)
                    times[label].append(round((perf_counter_ns() - started) / 1_000_000, 4))
                correct = (row["answer"] == (final or "") and
                           row["status"] == ("invalid" if final is None else "completed"))
                assert correct if label == "new" else correct == (name in {"final-only", "prose-in-final"})
                if label == "new":
                    assert row["agent_messages"] == messages
                outcome[label] = {"answer": row["answer"], "status": row["status"], "correct": correct}
        outcome["local_ms"] = times
        outcome["median_ms"] = {label: median(points) for label, points in times.items()}
        results.append(outcome)
    print(json.dumps({"old_commit": BASELINE, "new_runner_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                      "model_calls": 0, "model_tokens": 0, "fixtures": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
