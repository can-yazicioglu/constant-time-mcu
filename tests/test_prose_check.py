"""The prose check must report planted problems and ignore code."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check(tmp_path, name, content):
    f = tmp_path / name
    f.write_bytes(content.encode())
    r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "prose_check.py"), str(f)],
                       capture_output=True, text=True)
    return r.returncode, r.stdout


def test_reports_planted_problems(tmp_path):
    assert check(tmp_path, "a.c", "/* one; two */\nint x;\n")[0] == 1
    assert check(tmp_path, "b.md", "The optimizer works.\n")[0] == 1
    assert check(tmp_path, "c.md", "Dash — here.\n")[0] == 1
    assert check(tmp_path, "d.md", "En dash – here.\n")[0] == 1
    assert check(tmp_path, "e.py", 'def f():\n    """Do it; now."""\n    return 1\n')[0] == 1


def test_ignores_code_and_quoted_titles(tmp_path):
    assert check(tmp_path, "f.c", "int x; int y;\n")[0] == 0
    assert check(tmp_path, "g.md", "Code `a; b` and a title \"Analyzing Things\".\n")[0] == 0
    assert check(tmp_path, "h.py", "x = 1; y = 2\n")[0] == 0


def test_citation_file_keys_are_not_prose(tmp_path):
    assert check(tmp_path, "CITATION.cff", 'cff-version: 1.2.0\nlicense: MIT\ntitle: "A study"\n')[0] == 0
    assert check(tmp_path, "CITATION.cff", 'title: "We analyze it"\n')[0] == 1
