# team-skills

A shared Claude Code skill marketplace for one team. This repo is the Day 2 lab environment for the Claude Foundations workshop and it doubles as the take-home starter kit: clone it, rename it for your team, and start landing skills. Every skill merged here fires identically for everyone who installs it, so the team runs one procedure instead of eight private approximations.

## What is in the box

| Plugin | Contents |
|---|---|
| `meta` | The quality machinery. `skill-authoring` (how Claude writes a new skill for this repo), `review-checklist` (how Claude reviews a skill PR), and `catch-up` (recover the workshop end-state on any machine). Install first. |
| `starter` | One working example skill, `standup-summary`, demonstrating every convention in this repo. |

CI machinery lives in `scripts/lint_sizes.py`: the size gate that fails a PR when CLAUDE.md exceeds 150 lines or any SKILL.md exceeds 200 (constants at the top of the script; tune per team).

## Install

Add this repo as a marketplace in Claude Code, then install both plugins:

```
/plugin marketplace add <your-clone-of-this-repo>
/plugin install meta@team-skills
/plugin install starter@team-skills
```

After any merge to main, everyone reinstalls the changed plugin to pick up the new version.

## Catching up

Missed a workshop step, or setting up a fresh machine? Do not redo the labs; run the recovery flow:

- `scripts/catch_up.py` checks (and fixes what a script safely can) the deterministic half: prerequisites, repo structure, size budgets, CI gates. `--check` reports without changing anything. It ends by printing the Claude-side install steps it cannot run itself.
- The `catch-up` skill in the `meta` plugin wraps the whole flow: say "catch up my environment" and Claude runs the script, executes its listed steps, and audits your personal setup with you.
- Starting from zero, before anything is installed? The workshop's "Catch up my Claude environment" card carries the bootstrap prompt to paste into Claude Code.

## Try the starter skill

1. Use the sample CSV at `examples/standups.csv` (columns `date,person,yesterday,today,blockers`), or point at your own.
2. In a fresh session, say: "summarize the standups in examples/standups.csv".
3. The `standup-summary` skill should fire from that natural language, run its script, and return the digest. If you had to invoke it by name, that is the lesson: a skill you must call by name has a broken description.

## PR flow

1. Branch off main, one skill per branch.
2. Open a PR. Gates run in order: size lint (deterministic, cheapest first), then LLM review against `review-checklist`.
3. One human review required. The human owns judgment: is it true, is it safe, does the team need it, does it duplicate an existing skill.
4. Merge, bump versions per CLAUDE.md, everyone reinstalls.

## CI gates

Every PR to main runs two checks (`.github/workflows/skill-ci.yml`):

1. **Size lint**: `scripts/lint_sizes.py` enforces the context budgets. Deterministic, runs first.
2. **LLM review**: the Claude Code GitHub Action reviews the diff against `plugins/meta/skills/review-checklist/SKILL.md` and comments findings on the PR.

One-time setup per cohort repo:

- Add the `ANTHROPIC_API_KEY` repo secret (Settings > Secrets and variables > Actions). The key must belong to an account with API billing enabled; each review costs a few cents. No GitHub App install is needed: the workflow passes the built-in `GITHUB_TOKEN` to the review action.
- Branch protection on main: require both status checks (`size-lint`, `llm-review`) plus 1 approving review. Note: GitHub only allows branch protection on private repos under a paid plan (Pro for personal accounts, Team for orgs). On a free-plan private repo the API returns 403, the checks still run and report on every PR, but nothing blocks the merge button; either make the cohort repo public or put it in a paid org.
- Fill in `.github/CODEOWNERS` with your team lead's handle so that review is routed automatically.

## Teaching commentary: why standup-summary is shaped this way

Open `plugins/starter/skills/standup-summary/SKILL.md` alongside this section. Inline comments do not belong in a SKILL.md (they would be paid for on every run), so the commentary lives here.

**The description is the trigger.** The TRIGGER phrases ("summarize the standups", "what did the team do this week") are written verbatim, the way a teammate actually asks. Claude matches requests against descriptions, so vague wording ("helps with standups") either never fires or fires on everything. The SKIP clause names the near-misses: a single person's status and non-standup meeting notes should not wake this skill.

**The body is thin.** Four numbered steps, one action each, written for a competent new hire. It is instructions, not documentation. Everything with wiggle room (subject line, section order, plain text only) is pinned in the output format section, and one example sentence shows the target quality.

**The deterministic work lives in a script.** Parsing CSV rows, grouping by person, and counting blockers each have exactly one right answer, so they run in `scripts/summarize.py` instead of being sampled by a model. The test: if you could write a unit test for a step, it belongs in a script. The model keeps only the judgment (the summary paragraph) and is explicitly forbidden from recomputing the script's numbers. Two runs on the same CSV produce the same digest, every time. This is also why the skill refuses to hand-parse the CSV when the script fails: a silent fallback would reintroduce the variance the script exists to remove.

**It is small on purpose.** The whole skill is about 35 lines against a 200-line budget. Every line of a SKILL.md is paid in tokens whenever the skill fires, so the budget is a cost control, not a style preference.

## Writing your own

Say "write a new skill for the team repo" and the `skill-authoring` meta-skill walks Claude through the conventions. Read `CLAUDE.md` for the naming, budget, and versioning rules it enforces.

## Canary

This line exists to exercise the PR gates during cohort setup. Safe to remove.
