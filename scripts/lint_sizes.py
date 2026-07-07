#!/usr/bin/env python3
"""Fail CI when context files outgrow their budgets.

Every line of CLAUDE.md is paid on every request, and every line of a
SKILL.md is paid whenever the skill fires. Budgets are deliberate:
tune them for your team, but tune them on purpose.
"""
import argparse, sys
from pathlib import Path

CLAUDE_MD_MAX = 150
SKILL_MD_MAX = 200

def check(root: Path) -> list[str]:
    failures = []
    for path in sorted(root.rglob("*.md")):
        if ".git" in path.parts or "node_modules" in path.parts:
            continue
        budget = CLAUDE_MD_MAX if path.name == "CLAUDE.md" else \
                 SKILL_MD_MAX if path.name == "SKILL.md" else None
        if budget is None:
            continue
        lines = len(path.read_text().splitlines())
        if lines > budget:
            failures.append(f"{path.relative_to(root)}: {lines} lines (budget {budget})")
    return failures

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", type=Path)
    failures = check(ap.parse_args().root.resolve())
    for f in failures:
        print(f"FAIL {f}")
    if failures:
        print(f"\n{len(failures)} file(s) over budget. Cut before you ship.")
        return 1
    print("All context files within budget.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
