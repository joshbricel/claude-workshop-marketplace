import subprocess, sys
from pathlib import Path

SCRIPT = Path(__file__).parent / "lint_sizes.py"

def run(root):
    return subprocess.run([sys.executable, str(SCRIPT), "--root", str(root)],
                          capture_output=True, text=True)

def write(root, rel, lines):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(f"line {i}" for i in range(lines)) + "\n")

def test_passes_under_budget(tmp_path):
    write(tmp_path, "CLAUDE.md", 10)
    write(tmp_path, "plugins/x/skills/y/SKILL.md", 10)
    r = run(tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr

def test_fails_fat_claude_md(tmp_path):
    write(tmp_path, "CLAUDE.md", 151)
    r = run(tmp_path)
    assert r.returncode == 1
    assert "CLAUDE.md" in r.stdout and "151" in r.stdout

def test_fails_fat_skill(tmp_path):
    write(tmp_path, "plugins/x/skills/y/SKILL.md", 201)
    r = run(tmp_path)
    assert r.returncode == 1
    assert "SKILL.md" in r.stdout

def test_ignores_other_markdown(tmp_path):
    write(tmp_path, "README.md", 999)
    assert run(tmp_path).returncode == 0
