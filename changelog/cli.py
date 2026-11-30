"""`python3 -m changelog check [FILE]`: validate a changelog."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from .parser import Release, parse

_SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def problems(releases: list[Release]) -> list[str]:
    out: list[str] = []
    if not releases:
        return ["no releases found"]
    seen: set[str] = set()
    for r in releases:
        if r.version in seen:
            out.append(f"{r.version}: duplicate version")
        seen.add(r.version)
        if r.version != "Unreleased":
            if not _SEMVER.match(r.version):
                out.append(f"{r.version}: not a MAJOR.MINOR.PATCH version")
            if r.date is None:
                out.append(f"{r.version}: missing release date")
        if not r.sections:
            out.append(f"{r.version}: no entries")
    return out


def release_notes(releases: list[Release], version: str) -> str | None:
    """Markdown release notes for one version, or None if it does not exist."""
    for r in releases:
        if r.version == version:
            title = f"{r.version} ({r.date})" if r.date else r.version
            lines = [f"# {title}"]
            for name, items in r.sections.items():
                lines += ["", f"## {name}", *(f"- {i}" for i in items)]
            return "\n".join(lines)
    return None


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="changelog")
    sub = p.add_subparsers(dest="cmd", required=True)
    check = sub.add_parser("check", help="validate a changelog")
    check.add_argument("file", nargs="?", default="CHANGELOG.md")
    notes = sub.add_parser("notes", help="print release notes for one version")
    notes.add_argument("version", help='e.g. 1.1.0 or "Unreleased"')
    notes.add_argument("file", nargs="?", default="CHANGELOG.md")
    args = p.parse_args(argv)

    if args.cmd == "check":
        issues = problems(parse(Path(args.file).read_text()))
        for i in issues:
            print(i, file=sys.stderr)
        print("ok" if not issues else f"{len(issues)} problem(s)")
        return 1 if issues else 0
    if args.cmd == "notes":
        text = release_notes(parse(Path(args.file).read_text()), args.version)
        if text is None:
            print(f"version {args.version!r} not found", file=sys.stderr)
            return 1
        print(text)
        return 0
    return 2
