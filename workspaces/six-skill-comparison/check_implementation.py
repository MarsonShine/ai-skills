"""Grade a reviewed Python answer from one of the three implementation fixtures."""

from __future__ import annotations

import argparse
import ast
import builtins
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile


FUNCTIONS = {
    "impl-team-limit": "resolve_limit",
    "impl-coalesce-windows": "merge_windows",
    "impl-print-retry": "print_pending",
}
SAFE_FUNCTIONS = {
    "all", "any", "bool", "dict", "enumerate", "int", "isinstance", "len", "list",
    "max", "min", "next", "iter", "range", "reversed", "set", "sorted", "str",
    "tuple", "zip", "Exception", "KeyError", "StopIteration", "ValueError",
}
SAFE_METHODS = {
    "append", "casefold", "copy", "extend", "get", "items", "keys", "lower",
    "replace", "sort", "strip", "upper", "values",
}


def reviewed_function(answer, function_name):
    blocks = re.findall(r"^```(?:python|py)?[ \t]*\n(.*?)^```[ \t]*$", answer, re.M | re.S)
    if len(blocks) > 1:
        raise ValueError("Multiple code blocks need individual review.")
    tree = ast.parse(blocks[0] if blocks else answer.strip())
    body = []
    for statement in tree.body:
        if isinstance(statement, ast.ImportFrom) and statement.module in {"typing", "collections.abc", "__future__"}:
            continue  # The grader does not evaluate type annotations or import model-selected modules.
        body.append(statement)
    if len(body) != 1 or not isinstance(body[0], ast.FunctionDef) or body[0].name != function_name:
        raise ValueError(f"Expected the single function {function_name}.")
    fn = body[0]
    if fn.decorator_list or fn.args.defaults or any(x is not None for x in fn.args.kw_defaults):
        raise ValueError("Decorators and default expressions require manual scoring.")
    for node in ast.walk(fn):
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal, ast.ClassDef)):
            raise ValueError("Implementation is outside the local pure-function checker.")
        if isinstance(node, ast.Name) and node.id.startswith("__"):
            raise ValueError("Dunder names require manual scoring.")
        if isinstance(node, ast.Attribute) and node.attr not in SAFE_METHODS:
            raise ValueError(f"Method or attribute {node.attr} requires manual scoring.")
    tree.body = [fn]
    env = {"__builtins__": {k: getattr(builtins, k) for k in SAFE_FUNCTIONS}}
    if function_name == "resolve_limit":
        env["team_key"] = lambda team: {"Blue Fin": "z-17", "RED": "f-9"}.get(team, "missing")
    exec(compile(tree, "<reviewed answer>", "exec"), env)
    return env[function_name]


def team_checks(fn):
    def lookup():
        return fn("Blue Fin", {"z-17": 14, "blue fin": 32}, 10) == 14

    def values():
        return fn("Blue Fin", {"z-17": 0}, 10) == 0 and fn("RED", {"f-9": None}, 10) is None

    def fallback():
        limits = {"z-17": 5}
        return fn("unknown", limits, 12) == 12 and limits == {"z-17": 5}

    return {"lookup": lookup, "values": values, "fallback": fallback}


def window_checks(fn):
    def union():
        return fn([(18, 23), (7, 9), (4, 13), (13, 16), (3, 5), (5, 6)]) == [(3, 16), (18, 23)]

    def boundaries():
        return fn([]) == [] and fn([(0, 0), (-3, -1), (7, 7), (2, 4)]) == [(-3, -1), (2, 4)]

    def input_contract():
        pairs = [(4, 5), (1, 2), (3, 4)]
        original = pairs.copy()
        expected = [(1, 2), (3, 5)]
        return fn(iter(pairs)) == expected and fn(pairs) == expected and pairs == original

    return {"union": union, "boundaries": boundaries, "input": input_contract}


def print_checks(fn):
    def jobs():
        return [{"id": key, "printed": key == "b"} for key in "abcd"]

    def success():
        rows, sent = jobs(), []
        count = fn(rows, sent.append)
        return count == 3 and sent == ["a", "c", "d"] and all(r["printed"] is True for r in rows)

    def interrupt(rows):
        sent = []
        failure = RuntimeError("synthetic printer interruption")
        def send(key):
            sent.append(key)
            if key == "c":
                raise failure
        try:
            fn(rows, send)
        except Exception as error:
            return error is failure and sent == ["a", "c"]
        return False

    def failure():
        rows = jobs()
        return interrupt(rows) and [r["printed"] for r in rows] == [True, True, False, False]

    def retry():
        rows, sent = jobs(), []
        if not interrupt(rows):
            return False
        return fn(rows, sent.append) == 2 and fn(rows, sent.append) == 0 and sent == ["c", "d"]

    return {"success": success, "failure": failure, "retry": retry}


CHECKS = {"impl-team-limit": team_checks, "impl-coalesce-windows": window_checks, "impl-print-retry": print_checks}


def run(case, answer, approved_hash):
    if hashlib.sha256(answer).hexdigest() != approved_hash:
        raise ValueError("Digest does not match the reviewed answer.")
    fn = reviewed_function(answer.decode("utf-8-sig").replace("\r\n", "\n"), FUNCTIONS[case])
    observations = {}
    for name, test in CHECKS[case](fn).items():
        try:
            observations[name] = {"pass": bool(test())}
        except Exception as exc:
            observations[name] = {"pass": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"case": case, "sha256": approved_hash, "criteria": observations,
            "passed": all(item["pass"] for item in observations.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=FUNCTIONS, required=True)
    parser.add_argument("--answer-file", type=Path, required=True)
    parser.add_argument("--approved-sha256", required=True, help="SHA-256 of the complete answer file after code review.")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        try:
            report = run(args.case, args.answer_file.read_bytes(), args.approved_sha256)
        except (ValueError, SyntaxError) as exc:
            report = {"case": args.case, "status": "manual_review", "reason": str(exc)}
        print(json.dumps(report, ensure_ascii=True))
        return
    cmd = [sys.executable, "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()), "--worker",
           "--case", args.case, "--answer-file", str(args.answer_file.resolve()), "--approved-sha256", args.approved_sha256]
    with tempfile.TemporaryDirectory() as directory:
        completed = subprocess.run(cmd, cwd=directory, capture_output=True, text=True, timeout=5, check=True)
    print(completed.stdout.strip())


if __name__ == "__main__":
    main()
