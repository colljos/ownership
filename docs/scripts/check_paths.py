#!/usr/bin/env python3
"""Check the citations in the agent documentation.

1. Every cited path exists. A citation is a backticked path written from the
   repo root, or the target of a relative Markdown link.
2. Every paragraph, list item and table row carries at least one citation.

Usage: python3 docs/scripts/check_paths.py [file ...]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DOCS = ["AGENTS.md", "docs/spec.md", "docs/specs/*.md"]

TOP_DIRS = ("addons/", "odoo/", "docs/", "skills/", "setup/", "debian/", "doc/",
            ".claude/", ".github/")
ROOT_FILES = {p.name for p in ROOT.iterdir() if p.is_file()} | {"AGENTS.md", "README.md"}
# Created by following README.md, or by a later change: allowed to be absent.
MAY_BE_ABSENT = ("odoo.conf", ".venv", ".odoo-data", "addons/take_ownership")
FILE_SUFFIXES = (".py", ".js", ".xml", ".scss", ".css", ".csv", ".md", ".txt",
                 ".toml", ".cfg", ".json", ".conf", ".rng")

BACKTICKED = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\]\(([^)\s]+)\)")
FENCE = re.compile(r"^\s*(```|~~~)")
ITEM = re.compile(r"^\s*([-*+]|\d+\.)\s")


def cited_paths(doc: Path, line: str):
    """Yield (citation as written, resolved path or None if malformed)."""
    for target in LINK.findall(line):
        if "://" not in target and not target.startswith(("#", "mailto:")):
            yield target, doc.parent / target.split("#")[0]
    for token in BACKTICKED.findall(line):
        if any(c in token for c in " <>*{}$=()'\"") or "://" in token:
            continue  # code, a command, a placeholder or a pattern
        path = re.sub(r":\d+(-\d+)?$", "", token)
        if path.startswith(TOP_DIRS) or path in ROOT_FILES or path in MAY_BE_ABSENT:
            yield token, ROOT / path
        elif "/" in path and path.endswith(FILE_SUFFIXES):
            yield token, None  # a file path that is not written from the repo root


def blocks(lines: list[str]):
    """Yield (line number, text) for each paragraph, list item and table row."""
    start, buffer, fenced = 0, [], False
    for number, line in enumerate([*lines, ""], 1):
        is_fence = bool(FENCE.match(line))
        breaks = (is_fence or fenced or not line.strip()
                  or line.startswith(("#", "|")) or ITEM.match(line))
        if breaks and buffer:
            yield start, " ".join(buffer)
            buffer = []
        if is_fence:
            fenced = not fenced
        elif fenced or not line.strip() or line.startswith("#"):
            continue
        elif line.startswith("|"):
            following = lines[number] if number < len(lines) else ""
            is_rule = not line.strip("|-: ")
            is_header = following.startswith("|") and not following.strip("|-: ")
            if not is_rule and not is_header:
                yield number, line
        else:
            if not buffer:
                start = number
            buffer.append(line.strip())


def check(doc: Path) -> tuple[int, list[str]]:
    name = doc.relative_to(ROOT).as_posix()
    lines = doc.read_text(encoding="utf-8").splitlines()
    count, errors, fenced = 0, [], False
    for number, line in enumerate(lines, 1):
        if FENCE.match(line):
            fenced = not fenced
        if fenced:
            continue
        for written, path in cited_paths(doc, line):
            count += 1
            if path is None:
                errors.append(f"{name}:{number}: not from the repo root: {written}")
            elif not path.exists() and not written.startswith(MAY_BE_ABSENT):
                errors.append(f"{name}:{number}: missing: {written}")
    for number, text in blocks(lines):
        # A lead-in such as "Run the tests:" makes no claim of its own.
        if not text.endswith(":") and not any(cited_paths(doc, text)):
            errors.append(f"{name}:{number}: no citation: {text[:80]}")
    return count, errors


def main(args: list[str]) -> int:
    docs = [Path(a).resolve() for a in args] or sorted(
        path for pattern in DEFAULT_DOCS for path in ROOT.glob(pattern))
    total, errors = 0, []
    for doc in docs:
        count, found = check(doc)
        total += count
        errors += found
    print("\n".join(errors) or "All cited paths exist and every block cites one.")
    print(f"{len(docs)} files, {total} citations, {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
