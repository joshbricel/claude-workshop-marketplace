# CLAUDE.md, team-skills marketplace

This repo is the team's shared skill marketplace. Every skill a teammate ships here fires the same way for everyone who installs it, so the team runs one procedure instead of eight private approximations. Two plugins ship with the repo: `meta` (the quality machinery: authoring conventions and the review checklist) and `starter` (one working example skill). New team skills land as folders under an existing plugin, or as a new plugin when a domain earns one.

## Layout

```
.claude-plugin/marketplace.json      # declares plugins below
plugins/
  meta/
    .claude-plugin/plugin.json
    skills/
      skill-authoring/SKILL.md       # how to write a skill for this repo
      review-checklist/SKILL.md      # how to review a skill PR
      catch-up/SKILL.md              # recover the workshop end-state
  starter/
    .claude-plugin/plugin.json
    skills/
      standup-summary/
        SKILL.md                     # the exemplar: copy its shape
        scripts/summarize.py
scripts/
  lint_sizes.py                      # CI size gate, source of truth for budgets
  catch_up.py                        # deterministic half of the catch-up flow
```

## Naming

- Skill folders and names: kebab-case, lowercase (`standup-summary`, not `StandupSummary`).
- One purpose per skill. If a skill needs "and" to describe it, split it.
- No duplicate-purpose skills. Before adding one, search `plugins/*/skills/`. Extend the existing skill instead.

## Size budgets

`scripts/lint_sizes.py` is the source of truth and runs in CI. As shipped: CLAUDE.md max 150 lines, SKILL.md max 200 lines. Tune the constants for your team, but tune them on purpose. Run the lint before every PR:

```
python3 scripts/lint_sizes.py --root .
```

## PR flow

1. Branch off main, one skill (or one change) per branch.
2. Open a PR. CI gates run in order: size lint first, then LLM review against `review-checklist`.
3. One human review required. The human owns truth, safety, and whether the team needs it.
4. Merge. Everyone reinstalls the plugin to pick up the change.

## Versioning

- Any change under `plugins/{plugin}/`: bump that plugin's version in its `plugin.json` and in `marketplace.json` (marketplace.json wins if they drift).
- New plugin or structural change: bump the marketplace `metadata.version` too.
