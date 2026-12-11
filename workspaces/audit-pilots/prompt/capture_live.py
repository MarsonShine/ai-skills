"""Collect up to six shared responses for the prompt pilot, with no retries."""

import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1] / "six-skill-comparison"
sys.path.insert(0, str(BENCH))
import run


def main():
    cli = shutil.which("codex")
    if not cli:
        raise RuntimeError("Codex CLI unavailable")
    plan_path = BENCH / "runs/initial/plan.json"
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    cases = [case for case in plan["cases"] if case["skill"] == "implement-minimal-code"]
    assert len(cases) == 3 and all(not c["references"] for c in cases)
    directory = HERE / "live"
    directory.mkdir(exist_ok=True)
    for number in (1, 2):
        for case in cases:
            path = directory / f"{case['id']}--r{number}.json"
            # Reserve before the call: restarting never reruns a started sample.
            if path.exists():
                continue
            run.write_new(path, {"status": "started", "case": case["id"], "round": number})
            row = run.execute(cli, plan, case, "candidate", number, 1)
            row["old_answer"] = "\n\n".join(row["agent_messages"])
            path.write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"{path.name} {row['status']} {row['wall_seconds']}s", flush=True)
            if row["status"] != "completed":
                raise RuntimeError("Stopped after unsuccessful request")


if __name__ == "__main__":
    main()
