#!/usr/bin/env python3
"""Check that README.md lists exactly the skills under skills/."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
README = ROOT / "README.md"
START = "<!-- skills:start -->"
END = "<!-- skills:end -->"


def find_skills() -> list[Path]:
    return sorted(
        (path for path in SKILLS.iterdir() if path.is_dir() and (path / "SKILL.md").is_file()),
        key=lambda path: path.name,
    )


def read_skill(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8-sig")
    match = re.match(r"(?ms)---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", text)
    if not match:
        return "", ""
    return match[1], re.sub(r"(?s)<!--.*?-->", "", text[match.end():]).strip()


def read_frontmatter(header: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in header.splitlines():
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not match:
            continue
        value = match.group(2).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        fields[match.group(1)] = value
    return fields


def catalog(names: list[str]) -> str:
    return "\n".join([START, *[f"- `{name}`" for name in names], END])


def check_distribution(source: Path, distributions: dict[Path, dict[str, str]]) -> list[str]:
    """Optional cross-check of the source catalog and explicit Copilot targets."""
    from urllib.parse import unquote
    import yaml

    def tree(root):
        files = {}
        for path in root.rglob("*"):
            if path.is_file():
                data = path.read_bytes()
                if path.suffix.lower() in {".md", ".json", ".ts", ".yaml", ".yml", ".py"}:
                    data = data.replace(b"\r\n", b"\n")
                files[path.relative_to(root)] = data
        return files

    errors, owners = [], {}
    for host in (source, *distributions):
        rules = distributions.get(host, {})
        for entry in sorted(host.glob("*/SKILL.md")):
            folder = entry.parent.name
            header, instructions = read_skill(entry)
            try:
                meta = yaml.safe_load(header)
            except yaml.YAMLError:
                meta = None
            if not isinstance(meta, dict):
                errors.append(f"{entry}: missing or invalid YAML frontmatter")
                continue
            name, desc = meta.get("name"), meta.get("description")
            if name != folder:
                errors.append(f"{entry}: name {name!r} does not match folder")
            if not isinstance(desc, str) or not desc.strip():
                errors.append(f"{entry}: invalid description")
            if isinstance(name, str):
                hosts = owners.setdefault(name, set())
                if host in hosts or (hosts and name not in rules):
                    errors.append(f"{entry}: unexpected duplicate {name}")
                hosts.add(host)
            if host != source and folder not in rules:
                continue
            if not instructions:
                errors.append(f"{entry}: empty body")
            body = re.sub(r"(?ms)^ *(```|~~~).*?^ *\1[ \t]*$", "", instructions)
            # Inline Markdown links and explicit sibling skill paths in code spans.
            links = re.findall(r"\]\(([^)\s]+)", body)
            links.extend(re.findall(r"`(\.\./[\w-]+/SKILL\.md)`", body))
            for link in links:
                path = re.split(r"[?#]", link, 1)[0]
                if not path or re.search(r"^[a-zA-Z][\w+.-]*:|^//|[<>{}$]|\.\.\.", path):
                    continue
                if not (entry.parent / unquote(path)).exists():
                    errors.append(f"{entry}: broken local link {path}")
        for name, mode in rules.items():
            missing = [h for h in (source, host) if not (h / name / "SKILL.md").is_file()]
            for h in missing:
                errors.append(f"{h}: missing declared skill {name}")
            if mode in {"mirror", "runtime"} and not missing:
                original, copy = tree(source / name), tree(host / name)
                if mode == "runtime":
                    # Filter only the source. A reintroduced project eval is an extra file.
                    original = {p: data for p, data in original.items() if p.parts[0] != "evals"}
                for rel in sorted(original.keys() | copy.keys()):
                    if original.get(rel) != copy.get(rel):
                        errors.append(f"{host / name / rel}: mirror mismatch")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="rewrite the README catalog block")
    parser.add_argument("--projects", nargs=2, type=Path, metavar=("MS", "BOOKS"),
                        help="validate project distributions (requires PyYAML)")
    args = parser.parse_args()
    if args.projects:
        ms, books = [(root / ".github/skills").resolve() for root in args.projects]
        if ms == books:
            parser.error("--projects requires distinct MS and Books skill directories")

    skills = find_skills()
    if not skills:
        print(f"error: no skills found under {SKILLS}")
        return 1

    errors: list[str] = []
    for skill in skills:
        header, instructions = read_skill(skill / "SKILL.md")
        if not header:
            errors.append(f"{skill.name}: missing frontmatter")
            continue
        fields = read_frontmatter(header)
        if not instructions:
            errors.append(f"{skill.name}: empty body")
        if fields.get("name") != skill.name:
            errors.append(f"{skill.name}: name is {fields.get('name')!r}")
        if not fields.get("description"):
            errors.append(f"{skill.name}: description is empty")

    if args.projects:
        errors.extend(check_distribution(SKILLS, {
            ms: {"csharp-dotnet-code-checklist": "runtime"},
            books: {"translate-tech-en-zh": "override"},
        }))

    names = [skill.name for skill in skills]
    expected = catalog(names)

    text = README.read_text(encoding="utf-8")
    if START not in text or END not in text:
        errors.append(f"README is missing {START} / {END}")
    else:
        if args.write:
            text = re.sub(
                re.escape(START) + r".*?" + re.escape(END),
                expected,
                text,
                count=1,
                flags=re.DOTALL,
            )
            README.write_text(text, encoding="utf-8", newline="\n")
            print(f"updated {README.relative_to(ROOT)} with {len(names)} skills")
        current = re.search(re.escape(START) + r".*?" + re.escape(END), text, flags=re.DOTALL)
        if current is None or current.group(0) != expected:
            errors.append("README skill catalog is out of date; run with --write")

    if errors:
        print("skill catalog check failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"ok: {len(names)} skills; frontmatter and README catalog match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
