"""Run paired Codex evaluations against frozen local skill snapshots."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile
import time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASELINE = "a09b8ec61706558cc292a9576760b9d4055aa049"
SKILLS = ["business-solution-architect", "find-code-simplifications", "implement-minimal-code",
          "reviewable-change-slices", "review-code-change", "write-natural-prose"]
FILES = ["cases-content.json", "cases-engineering.json"]
HEADER = "请按随附的技能和所提供的材料完成用户请求，直接交付答案。使用题面提供的材料即可，无需使用工具。"
CLI_ARGS = [
    "exec", "--ignore-user-config", "--skip-git-repo-check", "--ephemeral",
    "--sandbox", "read-only", "--disable", "plugins", "--disable", "hooks",
    "--disable", "shell_tool", "--enable", "skip_host_skill_discovery",
    "-c", "project_doc_max_bytes=0", "-c", 'model_reasoning_effort="low"',
    "-c", 'approval_policy="never"', "--model", "gpt-6.2-sol", "--json", "-"
]


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def write_new(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def selected_cases(args, extra):
    cases = []
    for name in FILES:
        bundle = json.loads((HERE / name).read_text(encoding="utf-8-sig"))
        cases.extend(bundle["cases"] if isinstance(bundle, dict) else bundle)
    cases = [case for case in cases if case["skill"] in (args.skills or SKILLS)
             and (not args.cases or case["id"] in args.cases)]
    if args.skills and set(c["skill"] for c in cases) != set(args.skills):
        raise ValueError("Missing test cases for selected skills")
    ids = {c["id"] for c in cases}
    if args.cases and ids != set(args.cases):
        raise ValueError(f"Missing selected cases: {sorted(set(args.cases) - ids)}")
    cases.sort(key=lambda c: (SKILLS.index(c["skill"]), c["id"]))
    if len(set(c["id"] for c in cases)) != len(cases):
        raise ValueError("Case IDs must be unique")
    if extra.keys() - ids:
        raise ValueError("Supplementary criteria must refer to selected case IDs.")
    for c in cases:
        additions = extra.get(c["id"], {})
        if (not isinstance(additions, dict) or additions.keys() & c["criteria"].keys()
                or not all(isinstance(label, str) and label.strip() and isinstance(value, str) and value.strip()
                           for label, value in additions.items())):
            raise ValueError(f"Invalid or duplicate supplementary criterion for {c['id']}")
        c["criteria"].update(additions)
    return cases


def make_plan(args, cli, extra):
    cases = selected_cases(args, extra)
    old_plan = None
    baseline_source = {"kind": "git", "commit": BASELINE}
    if args.baseline_phase:
        parent = HERE / "runs" / args.baseline_phase / "plan.json"
        raw_plan = parent.read_bytes()
        old_plan = json.loads(raw_plan)
        if old_plan["phase"] != args.baseline_phase:
            raise ValueError("Frozen baseline phase does not match its directory.")
        baseline_source = {"kind": "phase", "phase": args.baseline_phase, "arm": "candidate",
                           "plan_sha256": hashlib.sha256(raw_plan).hexdigest()}
    sources = {"baseline": {}, "candidate": {}}
    for c in cases:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", c["id"]) or not c["request"] or not c["criteria"]:
            raise ValueError(f"Invalid case: {c['id']}")
        for resource in ["SKILL.md", *c["references"]]:
            relative = PurePosixPath(resource)
            if resource != "SKILL.md" and (not relative.parts or relative.parts[0] != "references"
                                           or ".." in relative.parts or "\\" in resource):
                raise ValueError(f"Invalid skill resource: {resource}")
            file = f"skills/{c['skill']}/{relative.as_posix()}"
            if file in sources["candidate"]:
                continue
            if old_plan is None:
                raw = subprocess.check_output(["git", "show", f"{BASELINE}:{file}"], cwd=ROOT)
                text = raw.decode("utf-8").replace("\r\n", "\n")
                old = {"sha256": sha(text), "text": text}
            else:
                old = old_plan["sources"]["candidate"].get(file)
                if old is None or old["sha256"] != sha(old["text"]):
                    raise ValueError(f"Missing or invalid baseline snapshot: {file}")
            sources["baseline"][file] = old
            text = (ROOT / file).read_bytes().decode("utf-8").replace("\r\n", "\n")
            sources["candidate"][file] = {"sha256": sha(text), "text": text}
    return {
        "baseline_commit": None if args.baseline_phase else BASELINE,
        "baseline_source": baseline_source, "candidate_source": {"kind": "worktree"},
        "skills": list(dict.fromkeys(c["skill"] for c in cases)), "phase": args.phase,
        "case_filter": sorted(args.cases or []), "extra_criteria_sha256": sha(canonical(extra)),
        "cli": subprocess.check_output([cli, "--version"], encoding="utf-8").strip(),
        "model_snapshot": None, "cli_args": CLI_ARGS, "header": HEADER,
        "judge_policy": "An answer passes a case if all its frozen criteria pass.",
        "method": "Explicit skill and case-selected references provided eagerly. Fresh empty directory and separate Codex process for each arm. Two rounds, reversing arm order. Criteria withheld.",
        "measurement": "perf_counter wall seconds from invocation to exit. Raw turn.completed.usage, with cached and reasoning subtotals, not added twice. No price estimate.",
        "max_concurrent_pairs": args.workers, "timeout_seconds": args.timeout,
        "rounds": 2, "cases": cases, "cases_sha256": sha(canonical(cases)), "sources": sources,
    }


def make_prompt(plan, c, arm):
    pieces = [plan["header"]]
    for resource in ["SKILL.md", *c["references"]]:
        text = plan["sources"][arm][f"skills/{c['skill']}/{resource}"]["text"]
        pieces.append(f"[{resource}]\n{text}")
    pieces.append(f"[用户请求]\n{c['request']}")
    return "\n\n".join(pieces)


def diagnostics(text):
    # Drop paths and tokens from infrastructure messages before preserving them.
    text = str(text).replace(str(Path.home()), "<home>")
    text = re.sub(r"https?://[^\s\]]+", "<url>", text)
    text = re.sub(r"(?i)(bearer\s+|sk-)[a-z0-9_.-]+", "<redacted>", text)
    return text[:1000]


def execute(cli, plan, c, arm, round_number, slot):
    prompt = make_prompt(plan, c, arm)
    with tempfile.TemporaryDirectory(prefix="paired-skill-") as scratch:
        final_message_path = Path(scratch) / "final-message.txt"
        at = datetime.now(timezone.utc).isoformat()
        started = time.perf_counter()
        try:
            proc = subprocess.run(
                [cli, *plan["cli_args"][:-1], "--output-last-message", str(final_message_path),
                 plan["cli_args"][-1]], cwd=scratch, input=prompt.encode("utf-8"),
                capture_output=True, timeout=plan["timeout_seconds"]
            )
            raw, err, code = proc.stdout, proc.stderr, proc.returncode
        except subprocess.TimeoutExpired as e:
            raw, err, code = e.stdout or b"", e.stderr or b"", None
        wall_seconds = round(time.perf_counter() - started, 3)
        answer = final_message_path.read_text(encoding="utf-8") if final_message_path.is_file() else ""
    answers, calls, notices = [], [], []
    usage = None
    completed = False
    for line in raw.decode("utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        event_type = event.get("type")
        if event_type == "turn.completed":
            completed = True
            usage = event.get("usage")
        elif event_type in ("error", "turn.failed"):
            notices.append(diagnostics(event.get("message") or event.get("error")))
        elif event_type == "item.completed":
            item = event["item"]
            kind = item["type"]
            if kind == "agent_message":
                answers.append(item["text"])
            elif kind in ("error", "warning"):
                notices.append(diagnostics(item.get("message") or kind))
            elif kind != "reasoning":
                calls.append(kind)
    status = "completed" if completed and code == 0 and answer.strip() and not calls else "invalid"
    if completed and not answer.strip():
        notices.append("Codex returned no final message in --output-last-message.")
    if code is None:
        status = "timeout"
    stderr = err.decode("utf-8", errors="replace").strip()
    if stderr:
        notices.append(diagnostics(stderr))
    return {"case": c["id"], "skill": c["skill"], "arm": arm, "round": round_number, "slot": slot,
            "started_utc": at, "wall_seconds": wall_seconds, "status": status, "exit_code": code,
            "prompt_sha256": sha(prompt), "usage": usage, "tool_calls": len(calls),
            "tool_types": calls, "notices": list(dict.fromkeys(notices)), "agent_messages": answers,
            "answer_source": "codex --output-last-message", "answer": answer}


def run_pair(job, cli, plan, directory, retry_failed):
    c, number, pair_index = job
    arms = ("baseline", "candidate") if (pair_index + number) % 2 else ("candidate", "baseline")
    for slot, arm in enumerate(arms, start=1):
        stem = f"{c['id']}--r{number}--{arm}"
        target = directory / f"{stem}.json"
        if target.is_file():
            continue
        previous = list(directory.glob(f"{stem}--invalid-*.json"))
        if previous and (not retry_failed or len(previous) >= 2):
            return False
        row = execute(cli, plan, c, arm, number, slot)
        if row["status"] != "completed":
            target = directory / f"{stem}--invalid-{len(previous)+1}.json"
        write_new(target, row)
        print(f"{stem}: {row['status']} {row['wall_seconds']}s", flush=True)
        if row["status"] != "completed":
            return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", default="initial")
    parser.add_argument("--skills", nargs="+", choices=SKILLS)
    parser.add_argument("--cases", nargs="+", help="Select only these case IDs.")
    parser.add_argument("--baseline-phase", help="Use the frozen candidate snapshots of this phase as baseline.")
    parser.add_argument("--extra-criteria", type=Path, help="Local JSON object mapping case IDs to extra criteria.")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=4)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--mode", choices=["plan", "pilot", "run"], default="plan")
    parser.add_argument("--retry-failed", action="store_true")
    args = parser.parse_args()
    if any(not re.fullmatch(r"[A-Za-z0-9_-]+", value)
           for value in (args.phase, args.baseline_phase) if value is not None):
        parser.error("Invalid phase identifier")
    if args.baseline_phase and args.phase.casefold() == args.baseline_phase.casefold():
        parser.error("A phase cannot be its own baseline.")
    if args.phase.casefold() == "initial" and (args.baseline_phase or args.extra_criteria or args.cases):
        parser.error("The initial phase is reserved for its original dataset and baseline.")
    extra = json.loads(args.extra_criteria.read_text(encoding="utf-8-sig")) if args.extra_criteria else {}
    if not isinstance(extra, dict):
        parser.error("Supplementary criteria must be a JSON object keyed by case ID.")
    cli = shutil.which("codex")
    if not cli:
        parser.error("codex CLI missing")
    directory = HERE / "runs" / args.phase
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "plan.json"
    if path.exists():
        plan = json.loads(path.read_text(encoding="utf-8"))
        if ((args.skills and set(plan["skills"]) != set(args.skills))
                or (not args.skills and not args.cases and plan["skills"] != SKILLS)
                or plan.get("case_filter", []) != sorted(args.cases or [])
                or plan.get("baseline_source", {}).get("phase") != args.baseline_phase
                or plan.get("extra_criteria_sha256", sha(canonical({}))) != sha(canonical(extra))
                or plan["max_concurrent_pairs"] != args.workers or plan["timeout_seconds"] != args.timeout
                or plan["phase"] != args.phase or sha(canonical(plan["cases"])) != plan["cases_sha256"]):
            parser.error("This phase is frozen; use its original settings or choose a new phase.")
    else:
        plan = make_plan(args, cli, extra)
        write_new(path, plan)
    jobs = [(case, n, i) for n in (1, 2) for i, case in enumerate(plan["cases"])]
    if args.mode == "plan":
        print(f"{len(jobs) * 2} calls planned in {directory}")
        return
    if args.mode == "pilot":
        jobs = jobs[:1]
    # Wait for the first complete pair before opening more sessions if the pilot is missing.
    if not run_pair(jobs[0], cli, plan, directory, args.retry_failed):
        raise SystemExit("Pilot failed. See the saved attempt.")
    # Complete each round before repeating cases, keeping all repetitions separate.
    for n in (1, 2):
        pending = [job for job in jobs[1:] if job[1] == n]
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(lambda job: run_pair(job, cli, plan, directory, args.retry_failed), pending))
        if not all(results):
            raise SystemExit("Incomplete pairs. Inspect saved attempts before retrying.")


if __name__ == "__main__":
    main()
