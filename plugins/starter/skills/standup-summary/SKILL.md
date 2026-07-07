---
name: standup-summary
description: Turn a CSV of daily standup rows into a weekly team digest. TRIGGER when the user says "summarize the standups", "what did the team do this week", or "build the standup summary". SKIP for a single person's status (just read their rows) and for non-standup meeting notes.
---

# Standup summary

Build a weekly digest from a standup CSV with columns: date,person,yesterday,today,blockers.

## Steps

1. Locate the standup CSV. If the user did not name a file, ask for the path; never invent rows.
2. Run the deterministic pass. The script lives in this skill's own `scripts/` folder: run it by the path relative to this SKILL.md (absolute path once installed), not relative to the user's project.

   ```
   python3 scripts/summarize.py path/to/standups.csv
   ```

   The script parses the rows, groups them by person, counts blockers, and prints a structured digest. Do not re-parse, re-group, or re-count in prose; the script's numbers are final.
3. Read the script output. Write a summary paragraph on top of it: 3 to 5 sentences covering the week's main thread, notable wins, and the open blockers by owner. Judgment only, no new numbers.
4. If the script exits nonzero, show the user its error message and stop. Do not hand-parse the CSV as a fallback.

## Output format

Subject: Standup digest, {team name}, week of {earliest date in the CSV}

Source {team name} from the user's request; if the request does not name a team, use the CSV filename instead.

Then, in order: your summary paragraph, one blank line, the script output verbatim.
Plain text. Keep every count and date from the script exactly as printed.

## Example summary sentence

Harvester telemetry dominated the week: Duncan and Gurney closed the ingestion backlog, and the only open blocker is spice-quota API access, waiting on Chani.
