---
name: catch-up
description: Bring a machine up to the workshop end-state (team marketplace installed, gates verified, personal setup within budget). TRIGGER when the user says "catch up my environment", "catch me up on the workshop", "set up the team skills environment", or "am I caught up". SKIP for authoring a new skill (use skill-authoring) and for reviewing a skill PR (use review-checklist).
---

<!-- Keep in sync with the catch-up-my-environment card in the workshop site (src/content/cards/catch-up-my-environment.mdx) -->

# Catch up

Recover the workshop end-state on this machine. The script owns every deterministic check; you run the parts only Claude can, then audit the personal side with the user.

## Steps

1. Locate the team repo. If the session is not inside a clone (no `.claude-plugin/marketplace.json`), ask the user for the team repo URL, clone it, and work from the repo root.
2. Run the deterministic pass and read every line of its output:

   ```
   python3 scripts/catch_up.py
   ```

   It reports PASS / FIXED / ACTION NEEDED per check and prints the Claude-side steps. Do not re-verify what it already verified.
3. Execute the Claude-side steps it lists: `/plugin marketplace add <repo root>`, `/plugin install meta@team-skills`, `/plugin install starter@team-skills`.
4. Verify with a paraphrase, no skill name: "what did the team get done this week? the standups are in examples/standups.csv". The standup-summary skill must fire and run its script.
5. Audit the personal side against the workshop end-state:
   - The user's own project CLAUDE.md within budget: run `python3 scripts/lint_sizes.py --root <their project>`.
   - At least one personal skill in `~/.claude/skills/` whose description carries TRIGGER and SKIP phrasing.
6. Fix gaps one at a time WITH the user: show the gap, propose the fix, apply on their yes. Never fix silently.
7. Hand back any ACTION NEEDED items the script cannot fix (gh auth, branch protection, the ANTHROPIC_API_KEY secret), each with the README section that covers it.

## Output

A short caught-up report: each check with its final status, the paraphrase test result, and remaining ACTION NEEDED items with owners.
