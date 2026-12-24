import argparse
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import yaml


DEFAULTS = Path(__file__).resolve().parents[1] / "assets/config.yaml"
INDEX = Path.home() / ".config/technology-radar/config.yaml"
PAGES = {
    "README.md": """# 个人技术雷达

[个人画像](profile.md) · [知识地图](knowledge-map.md) · [阅读清单](reading-list.md) · [反馈](feedback.md)

按象限在 radar 下查找技术档案。历期简报按年份保存在 reports 下。
专项调研放在 explorations，动手实践记录放在 experiments，停止跟踪的资料放在 archive。

## 最新报告
""",
    "profile.md": "# 个人画像\n\n## 职业与目标\n\n## 熟悉的技术与实践经验\n\n## 兴趣与待补领域\n",
    "knowledge-map.md": "# 知识地图\n\n仅根据本人确认的经验记录掌握程度，未记录的领域有待核实。\n",
    "reading-list.md": "# 阅读清单\n",
    "feedback.md": "# 推荐反馈\n",
}
FOLDERS = ("radar/techniques", "radar/tools", "radar/languages-and-frameworks",
           "radar/platforms", "reports", "experiments", "explorations", "archive")


def read(path):
    value = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict) or value.get("version") != 1:
        raise ValueError(f"Expected version 1 mapping in {path}")
    return value


def validate(data, defaults, key="config"):
    if type(data) is not type(defaults):
        raise ValueError(f"Invalid type for {key}")
    if isinstance(data, dict):
        for name, example in defaults.items():
            validate(data.get(name), example, f"{key}.{name}")
    elif isinstance(data, list):
        if not all(isinstance(item, str) and item.strip() for item in data):
            raise ValueError(f"Expected text entries in {key}")
    elif isinstance(data, int) and data < 0 or isinstance(data, str) and not data.strip():
        raise ValueError(f"Invalid value for {key}")


def checked(data):
    validate(data, read(DEFAULTS))
    weights = data["discovery"]["allocation"]
    if len(weights) != 4 or sum(weights.values()) != 100:
        raise ValueError("Allocation must total 100 across four categories")
    report = data["report"]
    if not report["reading_budget_minutes"] or not 0 < report["min_highlights"] <= report["max_highlights"]:
        raise ValueError("Invalid reading budget or highlight range")
    return data


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as temp:
        yaml.safe_dump(data, temp, allow_unicode=True, sort_keys=False)
    os.replace(temp.name, path)


def discover():
    roots = [Path.cwd(), *Path.cwd().parents, Path.home(), Path.home() / "repositories"]
    for parent in roots:
        books = parent / "Books"
        if (books / ".git").exists():
            return books.resolve() / "TechnologyRadar"
    return None


def run(args):
    index = args.index.expanduser().absolute()
    registry = read(index) if index.exists() else {"version": 1, "workspaces": {}}
    spaces = registry.get("workspaces")
    if not isinstance(spaces, dict):
        raise ValueError("Invalid workspace registry")
    active = registry.get("active_workspace", "personal")
    if args.action == "init" and index.exists() and not args.root:
        raise ValueError("Existing registry requires an explicit --root for init")
    if args.root:
        root = args.root.expanduser().resolve()
    elif index.exists():
        root = Path(spaces[active]["path"])
        if not root.is_absolute():
            raise ValueError("Expected absolute workspace path")
    else:
        root = discover()
        if args.action == "show":
            return {"status": "setup", "suggested_root": root}
    if root is None:
        raise ValueError("Specify --root or run from Books or a sibling repository")
    config = root / "config.yaml"
    if index.resolve().is_relative_to(root.resolve()):
        raise ValueError("Keep the user registry outside the workspace")
    if args.action == "init":
        if root.exists() and any(root.iterdir()):
            raise ValueError("Directory is not empty. Inspect with show before linking.")
        data = checked(read(args.settings or DEFAULTS))
        root.mkdir(parents=True, exist_ok=True)
        for folder in FOLDERS:
            (root / folder).mkdir(parents=True, exist_ok=True)
        for name, content in PAGES.items():
            with (root / name).open("x", encoding="utf-8") as page:
                page.write(content)
        with config.open("x", encoding="utf-8") as stream:
            yaml.safe_dump(data, stream, allow_unicode=True, sort_keys=False)
    if not (root / "profile.md").is_file() or not (root / "radar").is_dir():
        raise ValueError(f"Missing radar workspace at {root}")
    data = checked(read(config))
    if args.action == "update":
        section, field = args.field.split(".", 1)
        if not isinstance(data.get(section), dict) or field not in data[section]:
            raise ValueError("Expected an existing section.field")
        if config.is_symlink():
            raise ValueError("Cannot replace linked config")
        data[section][field] = yaml.safe_load(args.value)
        save(config, checked(data))
    if args.action in ("init", "link"):
        registry["active_workspace"] = "personal"
        spaces["personal"] = {"path": str(root)}
        save(index, registry)
    return {"status": args.action, "root": root, "config": data}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["show", "init", "link", "update"])
    parser.add_argument("--index", type=Path, default=INDEX)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--settings", type=Path)
    parser.add_argument("--field")
    parser.add_argument("--value")
    args = parser.parse_args()
    if args.action == "update" and (not args.field or args.value is None):
        parser.error("update requires --field and --value")
    if args.action == "link" and not args.root:
        parser.error("link requires --root")
    if args.settings and args.action != "init":
        parser.error("--settings is for init only")
    try:
        print(json.dumps(run(args), default=str, ensure_ascii=False))
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as error:
        parser.error(str(error))
