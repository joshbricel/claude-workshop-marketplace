#!/usr/bin/env python3
"""Catch this machine up to the team-skills workshop end-state.

Checks the deterministic half of the Day 2 setup and fixes what a script
safely can. Default mode checks and fixes; --check reports and changes
nothing. Steps only Claude Code can run (marketplace add, plugin installs)
are printed as a numbered block for the caller to execute.

Exit code: 0 when every check is PASS or FIXED, 1 when anything needs action.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

PASS = "PASS"
FIXED = "FIXED"
ACTION = "ACTION NEEDED"

MARKETPLACE = Path(".claude-plugin/marketplace.json")
WORKFLOW = Path(".github/workflows/skill-ci.yml")
# Both CI job names must exist, and llm-review must run after the size lint.
WORKFLOW_MARKERS = ("size-lint", "llm-review", "needs: size-lint")
REQUIRED_CHECKS = {"size-lint", "llm-review"}
NO_REPO_HELP = ("not inside a team-skills repo; ask your team lead for the "
                "repo URL, then rerun with --repo <url>")


class Report:
    """Collects (status, check, detail) rows and derives the exit code."""

    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str]] = []

    def add(self, status: str, check: str, detail: str) -> None:
        self.rows.append((status, check, detail))

    def exit_code(self) -> int:
        return 1 if any(s == ACTION for s, _, _ in self.rows) else 0


def check_prereqs(report: Report) -> None:
    """Report only: this script never installs tools."""
    for tool in ("git", "gh", "python3"):
        if shutil.which(tool):
            report.add(PASS, f"prereq {tool}", "on PATH")
        else:
            report.add(ACTION, f"prereq {tool}", "not on PATH; install it yourself")
    if shutil.which("gh"):
        ok = subprocess.run(["gh", "auth", "status"], capture_output=True).returncode == 0
        report.add(PASS if ok else ACTION, "gh auth",
                   "logged in" if ok else "run: gh auth login")


def locate_repo(start: Path, repo_url: str | None, fix: bool, report: Report) -> Path | None:
    """Find the team-skills repo root, cloning it when --repo allows."""
    if (start / MARKETPLACE).is_file():
        report.add(PASS, "repo context", f"team-skills repo at {start}")
        return start
    if repo_url is None:
        report.add(ACTION, "repo context", NO_REPO_HELP)
        return None
    dest = start / Path(repo_url.rstrip("/")).stem
    if (dest / MARKETPLACE).is_file():
        report.add(PASS, "repo context", f"existing clone at {dest}")
        return dest
    if not fix:
        report.add(ACTION, "repo context", f"would clone {repo_url} to {dest}")
        return None
    result = subprocess.run(["git", "clone", repo_url, str(dest)],
                            capture_output=True, text=True)
    if result.returncode != 0:
        report.add(ACTION, "repo context",
                   f"clone failed: {result.stderr.strip().splitlines()[-1]}")
        return None
    report.add(FIXED, "repo context", f"cloned {repo_url} to {dest}")
    return dest


def check_structure(root: Path, report: Report) -> None:
    """marketplace.json parses, plugin dirs exist, every skill has a SKILL.md."""
    try:
        data = json.loads((root / MARKETPLACE).read_text())
    except (OSError, json.JSONDecodeError) as exc:
        report.add(ACTION, "marketplace.json", f"missing or unparseable: {exc}")
        return
    plugins = data.get("plugins", [])
    report.add(PASS, "marketplace.json", f"parses, {len(plugins)} plugin(s) declared")
    for plugin in plugins:
        name = plugin.get("name", "?")
        source = plugin.get("source", "")
        plugin_dir = root / source
        if not (plugin_dir / ".claude-plugin" / "plugin.json").is_file():
            report.add(ACTION, f"plugin {name}",
                       f"missing {source}/.claude-plugin/plugin.json")
            continue
        skills_dir = plugin_dir / "skills"
        skills = sorted(d for d in skills_dir.iterdir() if d.is_dir()) \
            if skills_dir.is_dir() else []
        missing = [d.name for d in skills if not (d / "SKILL.md").is_file()]
        if missing:
            report.add(ACTION, f"plugin {name}",
                       f"skills missing SKILL.md: {', '.join(missing)}")
        else:
            report.add(PASS, f"plugin {name}",
                       f"plugin.json present, {len(skills)} skill(s) with SKILL.md")


def check_budgets(root: Path, report: Report) -> None:
    """Run the repo's own size lint; its budgets are the source of truth."""
    lint = root / "scripts" / "lint_sizes.py"
    if not lint.is_file():
        report.add(ACTION, "size budgets", "scripts/lint_sizes.py not found")
        return
    result = subprocess.run([sys.executable, str(lint), "--root", str(root)],
                            capture_output=True, text=True)
    if result.returncode == 0:
        report.add(PASS, "size budgets", "all context files within budget")
        return
    over = "; ".join(line.removeprefix("FAIL ")
                     for line in result.stdout.splitlines()
                     if line.startswith("FAIL "))
    report.add(ACTION, "size budgets", f"over budget: {over}")


def check_workflow(root: Path, report: Report) -> None:
    """String checks only: both gate jobs present and ordered."""
    workflow = root / WORKFLOW
    if not workflow.is_file():
        report.add(ACTION, "CI workflow", f"{WORKFLOW} missing")
        return
    text = workflow.read_text()
    missing = [marker for marker in WORKFLOW_MARKERS if marker not in text]
    if missing:
        report.add(ACTION, "CI workflow", f"missing: {', '.join(missing)}")
    else:
        report.add(PASS, "CI workflow", "size-lint and llm-review jobs present, ordered")


def gh_output(args: list[str], cwd: Path) -> str | None:
    """Run gh in cwd; None when gh is absent, fails, or times out."""
    if shutil.which("gh") is None:
        return None
    try:
        result = subprocess.run(["gh", *args], cwd=cwd, capture_output=True,
                                text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout if result.returncode == 0 else None


def check_remote(root: Path, report: Report, run_gh=gh_output) -> None:
    """Best effort, report only: branch protection and the Actions secret."""
    branch_out = run_gh(["repo", "view", "--json", "defaultBranchRef",
                         "-q", ".defaultBranchRef.name"], root)
    if branch_out is None:
        report.add(ACTION, "branch protection",
                   "gh cannot see a GitHub repo here; set protection per the README once it is on GitHub")
    else:
        branch = branch_out.strip() or "main"
        protection = run_gh(["api", f"repos/{{owner}}/{{repo}}/branches/{branch}/protection"], root)
        report.add(*grade_protection(branch, protection))
    secrets = run_gh(["secret", "list"], root)
    if secrets is not None and "ANTHROPIC_API_KEY" in secrets:
        report.add(PASS, "ANTHROPIC_API_KEY", "Actions secret set")
    else:
        report.add(ACTION, "ANTHROPIC_API_KEY",
                   "Actions secret not visible; llm-review needs it (README, CI gates)")


def grade_protection(branch: str, protection_json: str | None) -> tuple[str, str, str]:
    """Grade a branch protection API payload against the two-checks-plus-review bar."""
    if protection_json is None:
        return (ACTION, "branch protection",
                f"none on {branch}; require size-lint + llm-review + 1 review (README, CI gates)")
    try:
        data = json.loads(protection_json)
    except json.JSONDecodeError:
        data = {}
    status_checks = data.get("required_status_checks") or {}
    contexts = set(status_checks.get("contexts") or [])
    contexts |= {c.get("context") for c in status_checks.get("checks") or []}
    reviews = (data.get("required_pull_request_reviews") or {}) \
        .get("required_approving_review_count", 0)
    gaps = []
    missing = REQUIRED_CHECKS - contexts
    if missing:
        gaps.append(f"required checks missing: {', '.join(sorted(missing))}")
    if reviews < 1:
        gaps.append("no required approving review")
    if gaps:
        return (ACTION, "branch protection", "; ".join(gaps))
    return (PASS, "branch protection",
            f"{branch} requires both checks + {reviews} review(s)")


def print_claude_steps(root: Path | None) -> None:
    """The half a script cannot do: run these inside Claude Code."""
    target = root if root is not None else "<path-or-url-of-team-repo>"
    print("Claude-side steps (run inside Claude Code; a script cannot):")
    print(f"  1. /plugin marketplace add {target}")
    print("  2. /plugin install meta@team-skills")
    print("  3. /plugin install starter@team-skills")
    print("  4. Verify in a fresh session with a paraphrase, no skill name:")
    print('     "what did the team get done this week? the standups are in examples/standups.csv"')
    print("     standup-summary must fire and run its script.")


def print_summary(report: Report) -> None:
    width = max(len(check) for _, check, _ in report.rows)
    print("\nSummary")
    for status, check, detail in report.rows:
        print(f"  {status:<13}  {check:<{width}}  {detail}")
    counts = {s: sum(1 for row in report.rows if row[0] == s)
              for s in (PASS, FIXED, ACTION)}
    print(f"\n  {counts[PASS]} PASS, {counts[FIXED]} FIXED, {counts[ACTION]} ACTION NEEDED")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="report only, change nothing")
    parser.add_argument("--repo", help="team repo URL to clone when not already inside one")
    args = parser.parse_args()

    report = Report()
    check_prereqs(report)
    root = locate_repo(Path.cwd(), args.repo, fix=not args.check, report=report)
    if root is not None:
        check_structure(root, report)
        check_budgets(root, report)
        check_workflow(root, report)
        check_remote(root, report)
    print_claude_steps(root)
    print_summary(report)
    return report.exit_code()


if __name__ == "__main__":
    sys.exit(main())
