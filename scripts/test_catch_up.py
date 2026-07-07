import json
import shutil
from pathlib import Path

import catch_up
from catch_up import ACTION, FIXED, PASS, Report

SCRIPTS = Path(__file__).parent

MARKETPLACE = {
    "name": "team-skills",
    "metadata": {"version": "1.0.0"},
    "plugins": [
        {"name": "meta", "version": "1.0.0", "source": "./plugins/meta"},
    ],
}

WORKFLOW = """\
jobs:
  size-lint:
    steps: []
  llm-review:
    needs: size-lint
    steps: []
"""


def build_repo(root: Path) -> Path:
    """Minimal valid team-skills repo: one plugin, one skill, lint, workflow."""
    (root / ".claude-plugin").mkdir(parents=True)
    (root / ".claude-plugin/marketplace.json").write_text(json.dumps(MARKETPLACE))
    skill = root / "plugins/meta/skills/example"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("# example\n")
    plugin_meta = root / "plugins/meta/.claude-plugin"
    plugin_meta.mkdir(parents=True)
    (plugin_meta / "plugin.json").write_text('{"name": "meta", "version": "1.0.0"}')
    (root / "scripts").mkdir()
    shutil.copy2(SCRIPTS / "lint_sizes.py", root / "scripts/lint_sizes.py")
    workflow = root / ".github/workflows"
    workflow.mkdir(parents=True)
    (workflow / "skill-ci.yml").write_text(WORKFLOW)
    return root


def statuses(report: Report) -> set[str]:
    return {status for status, _, _ in report.rows}


def detail_for(report: Report, check: str) -> str:
    return next(detail for _, name, detail in report.rows if name == check)


def test_structure_passes_on_valid_repo(tmp_path):
    report = Report()
    catch_up.check_structure(build_repo(tmp_path), report)
    assert statuses(report) == {PASS}


def test_structure_fails_on_missing_plugin_dir(tmp_path):
    root = build_repo(tmp_path)
    shutil.rmtree(root / "plugins/meta")
    report = Report()
    catch_up.check_structure(root, report)
    assert ACTION in statuses(report)
    assert "plugin.json" in detail_for(report, "plugin meta")


def test_structure_fails_on_missing_skill_md(tmp_path):
    root = build_repo(tmp_path)
    (root / "plugins/meta/skills/example/SKILL.md").unlink()
    report = Report()
    catch_up.check_structure(root, report)
    assert "example" in detail_for(report, "plugin meta")


def test_structure_fails_on_unparseable_marketplace(tmp_path):
    root = build_repo(tmp_path)
    (root / ".claude-plugin/marketplace.json").write_text("not json {")
    report = Report()
    catch_up.check_structure(root, report)
    assert report.rows[0][0] == ACTION


def test_budgets_report_over_budget_skill(tmp_path):
    root = build_repo(tmp_path)
    fat = "\n".join(f"line {i}" for i in range(201)) + "\n"
    (root / "plugins/meta/skills/example/SKILL.md").write_text(fat)
    report = Report()
    catch_up.check_budgets(root, report)
    assert report.rows[0][0] == ACTION
    assert "SKILL.md" in report.rows[0][2]


def test_budgets_pass_on_valid_repo(tmp_path):
    report = Report()
    catch_up.check_budgets(build_repo(tmp_path), report)
    assert statuses(report) == {PASS}


def test_workflow_passes_with_both_jobs_ordered(tmp_path):
    report = Report()
    catch_up.check_workflow(build_repo(tmp_path), report)
    assert statuses(report) == {PASS}


def test_workflow_fails_without_ordering(tmp_path):
    root = build_repo(tmp_path)
    workflow = root / ".github/workflows/skill-ci.yml"
    workflow.write_text(WORKFLOW.replace("    needs: size-lint\n", ""))
    report = Report()
    catch_up.check_workflow(root, report)
    assert "needs: size-lint" in detail_for(report, "CI workflow")


def test_workflow_fails_when_missing(tmp_path):
    root = build_repo(tmp_path)
    (root / ".github/workflows/skill-ci.yml").unlink()
    report = Report()
    catch_up.check_workflow(root, report)
    assert statuses(report) == {ACTION}


def test_locate_repo_without_url_asks_team_lead(tmp_path):
    report = Report()
    assert catch_up.locate_repo(tmp_path, None, fix=True, report=report) is None
    assert "team lead" in detail_for(report, "repo context")


def test_locate_repo_check_mode_does_not_clone(tmp_path):
    report = Report()
    root = catch_up.locate_repo(tmp_path, "https://example.com/team-skills.git",
                                fix=False, report=report)
    assert root is None
    assert "would clone" in detail_for(report, "repo context")
    assert not (tmp_path / "team-skills").exists()


def test_remote_grades_fake_gh_output(tmp_path):
    protection = json.dumps({
        "required_status_checks": {"contexts": ["size-lint", "llm-review"]},
        "required_pull_request_reviews": {"required_approving_review_count": 1},
    })
    fake = {"repo": "main\n", "api": protection, "secret": "ANTHROPIC_API_KEY\tUpdated\n"}
    report = Report()
    catch_up.check_remote(tmp_path, report, run_gh=lambda args, cwd: fake[args[0]])
    assert statuses(report) == {PASS}


def test_remote_degrades_when_gh_fails(tmp_path):
    report = Report()
    catch_up.check_remote(tmp_path, report, run_gh=lambda args, cwd: None)
    assert statuses(report) == {ACTION}


def test_exit_codes():
    clean = Report()
    clean.add(PASS, "a", "ok")
    clean.add(FIXED, "b", "fixed")
    assert clean.exit_code() == 0
    dirty = Report()
    dirty.add(ACTION, "c", "broken")
    assert dirty.exit_code() == 1
