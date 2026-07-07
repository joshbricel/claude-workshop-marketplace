#!/usr/bin/env python3
"""Deterministic pass for the standup-summary skill.

Reads a standup CSV (date,person,yesterday,today,blockers), groups rows
by person, counts blockers, and prints a plain-text digest. The model
writes prose on top of this output; it never recomputes these numbers.
"""
import argparse
import csv
import sys
from pathlib import Path

REQUIRED_COLUMNS = {"date", "person", "yesterday", "today", "blockers"}


def load_rows(path: Path) -> list[dict]:
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            sys.exit(f"error: CSV missing columns: {', '.join(sorted(missing))}")
        rows = [r for r in reader if r["person"].strip()]
    if not rows:
        sys.exit("error: CSV has no standup rows")
    return rows


def digest(rows: list[dict]) -> str:
    by_person: dict[str, list[dict]] = {}
    for row in rows:
        by_person.setdefault(row["person"].strip(), []).append(row)

    dates = sorted(r["date"] for r in rows)
    seen_blockers: set[tuple[str, str]] = set()
    blockers = []
    for r in rows:
        person, text = r["person"].strip(), r["blockers"].strip()
        if not text or (person, text) in seen_blockers:
            continue
        seen_blockers.add((person, text))
        blockers.append((person, text))

    lines = [
        f"Standup digest: {dates[0]} to {dates[-1]}",
        f"People: {len(by_person)} | Updates: {len(rows)} | Blockers: {len(blockers)}",
        "",
    ]
    for person in sorted(by_person):
        entries = sorted(by_person[person], key=lambda r: r["date"])
        update_word = "update" if len(entries) == 1 else "updates"
        lines.append(f"## {person} ({len(entries)} {update_word})")
        for r in entries:
            lines.append(f"- {r['date']}: did: {r['yesterday'].strip()} | next: {r['today'].strip()}")
        lines.append("")

    lines.append("## Open blockers")
    if blockers:
        lines.extend(f"- {person}: {text}" for person, text in blockers)
    else:
        lines.append("- none reported")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv_path", type=Path, help="standup CSV with columns date,person,yesterday,today,blockers")
    args = ap.parse_args()
    if not args.csv_path.is_file():
        sys.exit(f"error: file not found: {args.csv_path}")
    print(digest(load_rows(args.csv_path)))


if __name__ == "__main__":
    main()
