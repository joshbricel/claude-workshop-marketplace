---
name: review-checklist
description: Run the structural (LLM) half of the team's skill review on a PR. TRIGGER when the user says "review this skill PR", "run the review checklist", or "check this skill before merge". SKIP for authoring a new skill (use skill-authoring) and for general code review outside this repo.
---

<!-- Keep in sync with the team-review-checklist card in the workshop site (src/content/cards/team-review-checklist.mdx) -->

# Review checklist

Apply the LLM column of the team review checklist to every skill changed in the PR. You are gate 2 of 3: the size lint (`scripts/lint_sizes.py`) already ran, and a human review follows you.

## The LLM reviewer checks (structure)

For each changed SKILL.md, verify:

1. Frontmatter complete: `name` and `description` present, name matches the folder.
2. Description has TRIGGER and SKIP phrasing, with real verbatim phrases, not vague.
3. Body under the 200-line budget, thin numbered steps.
4. Deterministic steps pushed to scripts, not inlined as prose rules.
5. No secrets, personal paths, or private context in any file.
6. Version bump present: the plugin's `plugin.json` version bumped for any change under that plugin, `marketplace.json` bumped on structural change.

## The human reviewer owns (judgment)

Do NOT rule on these; note that they belong to the human reviewer:

- Is it true: the procedure actually produces the claimed output.
- Is it safe: no action a teammate would regret firing by accident.
- Does the team need it: solves a shared problem, not one person's quirk.
- Does it duplicate an existing skill: extend that one instead.

## Fast rejections

- Description a colleague could not fire from natural language: back to the author.
- Body that reads like documentation instead of instructions to a new hire: back to the author.
- A skill nobody asked for twice: park it in the author's personal skills, not the team repo.

## Output contract

Either a short list of concrete issues, each with a file reference (`plugins/{plugin}/skills/{skill}/SKILL.md: issue`), or the single word LGTM. Nothing else.
