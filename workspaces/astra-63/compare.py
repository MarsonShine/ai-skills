"""Run the frozen response comparison with the existing paired runner."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, shutil, subprocess, sys
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "six-skill-comparison"))
import run

base = json.loads((here / "baseline.json").read_text(encoding="utf8"))
root = here.parents[2]
cli = shutil.which("codex")
out = here / ("replay" if "--replay" in sys.argv else "verified")
out.mkdir(exist_ok=True)
args = list(run.CLI_ARGS)
args[args.index("gpt-6.2-sol")] = "gpt-6.3-astra"
plan = dict(header="根据所附指令和材料回答。控制在 260 字以内，保留必要代码。", cli_args=args, timeout_seconds=180,
            cli=subprocess.check_output([cli,"--version"],text=True).strip(), sources={"baseline":{}, "candidate":{}})
cases = []
for ident, request, criterion, skill in json.loads((here / "cases.json").read_text(encoding="utf8")):
    project = "Books" if ident.startswith("B") else "MS.Microservice"
    paths = [(project,"AGENTS.md")]
    if skill == "translator":
        paths.append((project, ".github/agents/translator.agent.md"))
    elif skill == "translate-tech-en-zh":
        paths.append((project, ".github/skills/translate-tech-en-zh/SKILL.md"))
    elif skill:
        paths.append(("ai-skills",f"skills/{skill}/SKILL.md"))
    if ident == "E03":
        paths.append(("ai-skills",f"skills/{skill}/references/review-dimensions.md"))
    for i, (repo, name) in enumerate(paths):
        before = subprocess.check_output(["git","show",base[repo]["commit"]+":"+name],cwd=root/repo).decode().replace("\r\n","\n")
        assert run.sha(before) == base[repo]["sha256_lf"][name]
        after = (root/repo/name).read_text(encoding="utf8")
        key = f"skills/{ident}/" + ("SKILL.md" if i == 0 else name)
        for arm, content in [("baseline",before),("candidate",after)]:
            plan["sources"][arm][key] = {"text":content}
    cases.append(dict(id=ident, skill=ident, request=request, references=[n for _,n in paths[1:]]))
manifest = {**plan,"cases":cases,"sources":{arm:{k:run.sha(v["text"]) for k,v in items.items()} for arm,items in plan["sources"].items()}}
lock = here / "verified-manifest.json"
if lock.exists():
    if json.loads(lock.read_text(encoding="utf8")) != manifest:
        raise SystemExit("Changed inputs: archive the previous run first.")
else:
    run.write_new(lock,manifest)
# Always verify stored responses before counting or resuming them.
for case in cases:
    for arm in ("baseline", "candidate"):
        path = out / (case["id"] + "--r1--" + arm + ".json")
        if path.exists():
            result = json.loads(path.read_text(encoding="utf8"))
            if (result["status"] != "completed" or result["arm"] != arm
                    or result["prompt_sha256"] != run.sha(run.make_prompt(plan, case, arm))):
                raise SystemExit(f"Invalid stored response: {path}")
        elif "--check" in sys.argv:
            raise SystemExit(f"Missing response: {path}")
if "--check" in sys.argv:
    print(f"Verified {len(cases)} pairs against both prompt hashes.")
    sys.exit(0)

def pair(i):
    return run.run_pair((cases[i],1,i),cli,plan,out,"--retry" in sys.argv)
if not pair(0):
    raise SystemExit("First pair unavailable. Inspect the saved diagnostic.")
with ThreadPoolExecutor(max_workers=3) as pool:
    results = list(pool.map(pair,range(1,len(cases))))
sys.exit(0 if all(results) else 1)
