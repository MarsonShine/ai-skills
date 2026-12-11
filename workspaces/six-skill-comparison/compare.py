"""Prepare blind grading packets and report paired quality, latency and usage."""

import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean, median


ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def samples(phase):
    directory = ROOT / "runs" / phase
    plan = read(directory / "plan.json")
    cases = {case["id"]: case for case in plan["cases"]}
    runs = {}
    for case_id in cases:
        for round_number in range(1, plan["rounds"] + 1):
            for arm in ("baseline", "candidate"):
                stem = f"{case_id}--r{round_number}--{arm}"
                path = directory / f"{stem}.json"
                run = read(path) if path.exists() else {"status": "missing"}
                run["blind_id"] = hashlib.sha256(f"{phase}/{stem}".encode()).hexdigest()[:10]
                runs[(case_id, round_number, arm)] = run
    return cases, runs


def blind_packet(cases, runs, skill):
    packet = {}
    for case_id, case in cases.items():
        if case["skill"] != skill:
            continue
        answers = {
            run["blind_id"]: run["answer"]
            for (name, _, _), run in runs.items()
            if name == case_id and run["status"] == "completed"
        }
        if answers:
            packet[case_id] = {"request": case["request"], "criteria": case["criteria"],
                               "answers": dict(sorted(answers.items()))}
    return packet


def matching_direction(pairs, metric):
    # The protocol requires both repeats on at least two distinct tasks.
    directions = {"increase": [], "decrease": []}
    for case_id in sorted({p["case"] for p in pairs}):
        case_pairs = [p for p in pairs if p["case"] == case_id]
        if len(case_pairs) < 2:
            continue
        for label, sign in (("increase", 1), ("decrease", -1)):
            qualifies = True
            for pair in case_pairs:
                old, new = pair["baseline"][metric], pair["candidate"][metric]
                threshold = max(2, old * 0.2) if metric == "seconds" else old * 0.1
                if (new - old) * sign < threshold:
                    qualifies = False
            if qualifies:
                directions[label].append(case_id)
    return directions


def summary(cases, runs, phase, skill):
    grades = read(ROOT / "grades" / phase / f"{skill}.json")
    pairs, incomplete = [], []
    task_rounds = sorted({(c, r) for c, r, _ in runs if cases[c]["skill"] == skill})
    for case_id, round_number in task_rounds:
        pair = {"case": case_id, "round": round_number}
        for arm in ("baseline", "candidate"):
            run = runs.get((case_id, round_number, arm))
            if not run or run["status"] != "completed":
                incomplete.append([case_id, round_number, arm, run["status"] if run else "missing"])
                continue
            grade = grades[case_id][run["blind_id"]]
            if not set(grade["fail"]).issubset(cases[case_id]["criteria"]):
                raise ValueError(f"Unknown criterion for {case_id}: {grade['fail']}")
            u = run["usage"]
            pair[arm] = {
                "passed": not grade["fail"], "fail": grade["fail"], "id": run["blind_id"],
                "seconds": run["wall_seconds"], "input": u["input_tokens"],
                "output": u["output_tokens"], "cached_input": u["cached_input_tokens"],
                "total": u["input_tokens"] + u["output_tokens"],
            }
        if "baseline" in pair and "candidate" in pair:
            pairs.append(pair)
    if not pairs:
        raise ValueError(f"No complete pairs for {skill}")
    report = {"skill": skill, "complete_pairs": len(pairs), "incomplete": incomplete}
    failures = [read(path) for path in sorted((ROOT / "runs" / phase).glob("*--invalid-*.json"))]
    report["failed_attempts"] = [
        {k: run.get(k) for k in ("case", "round", "arm", "status", "wall_seconds", "usage")}
        for run in failures if run["skill"] == skill
    ]
    for arm in ("baseline", "candidate"):
        side = [p[arm] for p in pairs]
        report[arm] = {
            "passed": sum(s["passed"] for s in side),
            "criteria_passed": sum(len(cases[p["case"]]["criteria"]) - len(p[arm]["fail"])
                                   for p in pairs),
            "median_seconds": round(median(s["seconds"] for s in side), 3),
            **{f"mean_{field}": round(mean(s[field] for s in side), 1)
               for field in ("input", "cached_input", "output", "total")},
        }
    report["wins"] = [[p["case"], p["round"]] for p in pairs if not p["baseline"]["passed"] and p["candidate"]["passed"]]
    report["losses"] = [[p["case"], p["round"]] for p in pairs if p["baseline"]["passed"] and not p["candidate"]["passed"]]
    report["time_directions"] = matching_direction(pairs, "seconds")
    report["token_directions"] = matching_direction(pairs, "total")
    report["pairs"] = pairs
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("blind", "summary"))
    parser.add_argument("--phase", default="initial")
    parser.add_argument("--skill", required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    cases, runs = samples(args.phase)
    if args.mode == "blind":
        result = blind_packet(cases, runs, args.skill)
    else:
        result = summary(cases, runs, args.phase, args.skill)
    data = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(data, encoding="utf-8")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
