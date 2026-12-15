#!/usr/bin/env python3

from __future__ import annotations

import argparse
import os
from getpass import getpass
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
DEFAULT_ENV_FILE = SKILL_ROOT / ".env.local"


def default_env_file() -> Path:
    return DEFAULT_ENV_FILE


def _parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values

    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def read_credentials(env_file: str | Path | None = None, *, access_key: str | None = None,
                     secret_key: str | None = None) -> tuple[str | None, str | None]:
    """Choose a single account. Never combine keys from different sources."""
    path = Path(env_file).expanduser().resolve() if env_file else default_env_file()
    if access_key is not None or secret_key is not None:
        return _pair(access_key, secret_key, "arguments")
    values = _parse_env_file(path)
    if "LIBLIB_ACCESS_KEY" in values or "LIBLIB_SECRET_KEY" in values:
        return _pair(values.get("LIBLIB_ACCESS_KEY"), values.get("LIBLIB_SECRET_KEY"), str(path))
    if "LIBLIB_ACCESS_KEY" in os.environ or "LIBLIB_SECRET_KEY" in os.environ:
        return _pair(os.getenv("LIBLIB_ACCESS_KEY"), os.getenv("LIBLIB_SECRET_KEY"), "environment")
    return None, None


def _pair(access_key: str | None, secret_key: str | None, source: str) -> tuple[str, str]:
    for name, value in (("LIBLIB_ACCESS_KEY", access_key), ("LIBLIB_SECRET_KEY", secret_key)):
        if not value or not value.strip() or "\n" in value or "\r" in value:
            raise SystemExit(f"Missing or invalid {name} in {source}. Configure both keys together locally.")
    return access_key.strip(), secret_key.strip()


def _update_file(path: Path, pair: tuple[str, str] | None) -> None:
    raw = path.read_bytes() if path.exists() else b""
    bom = b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b""
    lines = raw.removeprefix(bom).splitlines(keepends=True)
    keep = [line for line in lines if not (
        b"=" in line and line.split(b"=", 1)[0].strip() in (b"LIBLIB_ACCESS_KEY", b"LIBLIB_SECRET_KEY")
    )]
    if pair is None and keep == lines:
        return
    content = b"".join(keep)
    if pair:
        newline = b"\r\n" if b"\r\n" in raw else b"\n"
        if content and not content.endswith((b"\n", b"\r")):
            content += newline
        content += b"LIBLIB_ACCESS_KEY=" + pair[0].encode() + newline
        content += b"LIBLIB_SECRET_KEY=" + pair[1].encode() + newline
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb", opener=lambda name, flags: os.open(name, flags, 0o600)) as stream:
        stream.write(bom + content)


def write_credentials(
    access_key: str,
    secret_key: str,
    env_file: str | Path | None = None,
) -> Path:
    path = Path(env_file).expanduser().resolve() if env_file else default_env_file()
    _update_file(path, _pair(access_key, secret_key, "arguments"))
    return path


def clear_credentials(env_file: str | Path | None = None) -> Path:
    path = Path(env_file).expanduser().resolve() if env_file else default_env_file()
    _update_file(path, None)
    return path


def prompt_for_credentials() -> tuple[str, str]:
    access_key = input("Liblib AccessKey: ").strip()
    secret_key = getpass("Liblib SecretKey: ").strip()
    if not access_key or not secret_key:
        raise SystemExit("Both AccessKey and SecretKey are required.")
    return access_key, secret_key


def prompt_should_save(env_file: str | Path | None = None) -> bool:
    path = Path(env_file).expanduser().resolve() if env_file else default_env_file()
    answer = input(f"Save credentials to {path}? [y/N]: ").strip().lower()
    return answer in {"y", "yes"}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage stored Liblib credentials.")
    parser.add_argument("--env-file", help="Custom .env path.")
    parser.add_argument("--show-path", action="store_true", help="Print the credential file path.")
    parser.add_argument("--read", action="store_true", help="Print whether credentials are available.")
    parser.add_argument("--save", action="store_true", help="Prompt for and save credentials.")
    parser.add_argument("--clear", action="store_true", help="Clear only the stored Liblib keys.")
    parser.add_argument("--access-key", help="AccessKey to save.")
    parser.add_argument("--secret-key", help="SecretKey to save.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    env_file = Path(args.env_file).expanduser().resolve() if args.env_file else default_env_file()

    if args.show_path:
        print(env_file)
        return 0

    if args.clear:
        clear_credentials(env_file)
        print(f"Cleared Liblib keys in {env_file}")
        return 0

    if args.save:
        access_key = args.access_key
        secret_key = args.secret_key
        if access_key is None and secret_key is None:
            access_key, secret_key = prompt_for_credentials()
        path = write_credentials(access_key, secret_key, env_file)
        print(f"Saved credentials to {path}")
        return 0

    if args.read:
        access_key, secret_key = read_credentials(env_file, access_key=args.access_key, secret_key=args.secret_key)
        status = "configured" if access_key and secret_key else "missing"
        print(f"{status} {env_file}")
        return 0

    raise SystemExit("Choose one of --show-path, --read, --save, or --clear.")


if __name__ == "__main__":
    raise SystemExit(main())
