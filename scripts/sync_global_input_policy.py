"""Project the Harness input policy into explicitly selected personal instructions."""
import argparse
import hashlib
from pathlib import Path
import re


TEMPLATE = Path(__file__).resolve().parents[1] / "skills/bootstrap-harness/templates/AGENTS.managed.md"
START = "<!-- ai-skills:input-policy "
END = "<!-- /ai-skills:input-policy -->"


def digest(body):
    return hashlib.sha256(body.replace("\r\n", "\n").encode()).hexdigest()


def project(text, policy):
    newline = "\r\n" if "\r\n" in text else "\n"
    block = f"{START}{digest(policy)} -->\n{policy}{END}".replace("\n", newline)
    if "ai-skills:input-policy" not in text:
        if text:
            text += newline if text.endswith("\n") else newline * 2
        return text + block + newline
    match = re.search(re.escape(START) + r"([0-9a-f]{64}) -->\r?\n(.*?)" + re.escape(END), text, re.S)
    if text.count("ai-skills:input-policy") != 2 or not match or digest(match[2]) != match[1]:
        raise ValueError("edited or invalid input policy block")
    return text[:match.start()] + block + text[match.end():]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    parser.add_argument("--write", action="store_true", help="apply the previewed changes")
    args = parser.parse_args()
    sections = re.findall(r"^## Untrusted input\n.*?(?=^## |\Z)", TEMPLATE.read_text(encoding="utf-8"), re.M | re.S)
    if len(sections) != 1 or not sections[0].partition("\n")[2].strip():
        parser.error("expected one nonempty Untrusted input section")
    pending = {}
    for path in args.files:
        if path.resolve() != path.absolute() or (path.exists() and not path.is_file()):
            parser.error(f"expected a regular file without links: {path}")
        before = path.read_bytes().decode("utf-8") if path.exists() else ""
        try:
            after = project(before, sections[0].rstrip() + "\n")
        except ValueError as error:
            parser.error(f"{path}: {error}")
        if after != before:
            pending[path] = after
    for path, after in pending.items():
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(after.encode("utf-8"))
        print("updated" if args.write else "would update", path)
    print(len(pending), "changes" if args.write else "pending changes")


if __name__ == "__main__":
    main()
