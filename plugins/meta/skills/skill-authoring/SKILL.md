---
name: skill-authoring
description: Author a new skill for the team skills repo following its conventions. TRIGGER when the user says "write a new skill for the team repo", "add a skill to the marketplace", "turn this prompt into a team skill", or "scaffold a skill". SKIP for reviewing an existing skill PR (use review-checklist) and for personal skills outside this repo.
---

# Skill authoring

Write a new skill for this repo so it passes the size lint, the LLM review, and the human review on the first PR.

## Steps

1. Confirm the skill earns a folder: the workflow has been typed at least three times and more than one person needs it. If not, tell the user to keep it as a personal skill.
2. Search `plugins/*/skills/` for an existing skill with the same purpose. If one exists, extend it instead and stop here.
3. Pick the home: `plugins/{plugin}/skills/{skill-name}/`. The folder name is the skill name: kebab-case, lowercase, one purpose. `standup-summary`, not `helper` or `standup-and-retro`.
4. Write the frontmatter:
   - `name`: matches the folder exactly.
   - `description`: one line on what it does, then TRIGGER phrases written verbatim the way the team actually asks (three or more), then SKIP cases naming the near-misses that must not fire it. A vague description either never fires or fires on everything.
5. Write the body as a thin numbered procedure: one action per step, written for a competent new hire. Add an exact output format section and one example item showing target quality.
6. Apply the script-first rule: any step you could write a unit test for (parsing, math, dates, formatting, validation) goes in a script under the skill's `scripts/` subfolder, and the body shrinks to one instruction that runs it. The model keeps only judgment: reading messy input, deciding what matters, writing prose. See `plugins/starter/skills/standup-summary/` for the shape.
7. Run the script yourself against sample input and confirm it works. A skill that ships an untested script fails human review.
8. Check budgets before the PR (the lint also runs in CI and blocks merge):

   ```
   python3 scripts/lint_sizes.py --root .
   ```

   As shipped: SKILL.md max 200 lines, CLAUDE.md max 150. Aim far under; the exemplar does its whole job in about 35.
9. Bump the plugin's version in its `plugin.json` and in `.claude-plugin/marketplace.json`. Any change under a plugin's directory bumps that plugin; a new plugin also bumps the marketplace version.
10. Open the PR: one skill per branch. State in the PR body what the skill does, who asked for it, and how you tested the script.

## Output

A new `plugins/{plugin}/skills/{skill-name}/` folder containing SKILL.md (and `scripts/` when the workflow has deterministic steps), version bumps in both JSON files, and a passing lint run.
