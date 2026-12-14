"""The prose check must report planted problems and ignore code."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check(tmp_path, name, content):
    f = tmp_path / name
    f.write_bytes(content.encode())
    r = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts" / "prose_check.py"), str(f)],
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
    for key in ("title", "message", "abstract"):
        assert check(tmp_path, "CITATION.cff", f'{key}: "We analyze it"\n')[0] == 1, key


# a problem in each kind of file that the check reads: comments of assembly (/* */, //, @
# and #), C (// as well), shell scripts (also after code), Makefiles, YAML (.yml and .yaml),
# TOML, .cfg and .gitignore files, C headers, linker scripts and the lock file, the three
# comment keys of JSON, Python comments and the docstrings of modules, classes and async
# functions, plain text, Markdown and LICENSE
KINDS = (("a.s", "    mov r0, r1  @ one; two\n"), ("b.S", "/* one; two */\n"),
         ("c.sh", "# one; two\necho a\n"), ("Makefile", "# one; two\nall:\n\ttrue\n"),
         ("d.yml", "# one; two\nkey: value\n"), ("e.json", '{"comment": "one; two"}\n'),
         ("f.py", "x = 1  # one; two\n"), ("g.txt", "one; two\n"),
         ("k.py", '"""A module docstring; one."""\nx = 1\n'), ("l.h", "/* one; two */\n"),
         ("m.json", '{"note": "one; two"}\n'), ("n.json", '{"description": "one; two"}\n'),
         ("o.sh", "echo a  # one; two\n"), ("LICENSE", "one; two\n"),
         ("p.ld", "/* one; two */\nSECTIONS { . = 0x10000; }\n"), ("q.lock", "# one; two\npkg==1.0\n"),
         ("y.c", "int x; // one; two\n"), ("z.s", "    nop  # one; two\n"), ("x.s", "    nop  // one; two\n"),
         ("ka.py", 'class A:\n    """A class; one."""\n'), ("kb.py", 'async def f():\n    """Do it; now."""\n'),
         (".gitignore", "# one; two\nbuild/\n"), ("t.yaml", "# one; two\nkey: value\n"),
         ("u.toml", "# one; two\nkey = 1\n"), ("v.cfg", "# one; two\n[section]\n"), ("w.md", "one; two\n"),
         ("CITATION.cff", 'title: "one; two"\n'))


def test_reports_problems_in_every_kind_of_file_that_it_reads(tmp_path):
    for name, content in KINDS:
        assert check(tmp_path, name, content)[0] == 1, name
    # code and other values in the same kinds of file are not prose
    for name, content in (("h.s", "    mov r0, r1\n"), ("i.sh", "echo a; echo b\n"), ("j.json", '{"value": "a; b"}\n'),
                          ("r.ld", "SECTIONS { . = 0x10000; }\n"), ("s.lock", "pkg==1.0 \\\n    --hash=sha256:ab\n")):
        assert check(tmp_path, name, content)[0] == 0, name


def test_commit_messages_are_prose(tmp_path):
    # --commits reads the subject and the body of the messages of the history of the
    # repository that holds the script
    import shutil
    for i, (paragraphs, status) in enumerate(((["Add a file"], 0), (["Add a file; and more"], 1),
                                              (["Add a file", "With a body; and more"], 1))):
        repo = tmp_path / str(i)
        (repo / "scripts").mkdir(parents=True)
        shutil.copy(ROOT / "scripts" / "prose_check.py", repo / "scripts")
        git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false"]
        subprocess.run(git[:3] + ["init", "-q"], check=True)
        subprocess.run(git + ["commit", "-q", "--allow-empty"] + [a for p in paragraphs for a in ("-m", p)], check=True)
        r = subprocess.run([sys.executable, "-I", "-B", str(repo / "scripts" / "prose_check.py"), "--commits", "HEAD"],
                           capture_output=True, text=True)
        assert r.returncode == status, (paragraphs, r.stdout)


# every folder in which git tracks a file of this repository, at every depth
FOLDERS = ("", ".github/workflows", "config", "config/ld", "controls", "corpus", "corpus/tierA", "ctmcu", "docs",
           "docs/figures", "docs/results", "results", "runtime", "runtime/include", "scripts", "tests", "tests/golden")


def test_the_folders_are_those_of_the_repository():
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True).stdout
    assert sorted({p.rsplit("/", 1)[0] if "/" in p else "" for p in out.split("\n") if p}) == sorted(FOLDERS)


def test_without_arguments_the_check_reads_the_files_that_git_tracks(tmp_path):
    # a problem in a file that git tracks fails the check, in a file of every kind that the
    # check reads and in every folder, the same problems in files that git does not track do not
    import shutil
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    shutil.copy(ROOT / "scripts" / "prose_check.py", repo / "scripts")
    names = [str(Path(folder) / name) for folder in FOLDERS for name, _ in KINDS]
    for folder in FOLDERS:
        (repo / folder).mkdir(parents=True, exist_ok=True)
        for name, content in KINDS:
            (repo / folder / name).write_bytes(content.encode())
    git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false"]
    subprocess.run(git[:3] + ["init", "-q"], check=True)
    subprocess.run(git + ["add", "scripts/prose_check.py"], check=True)
    run = [sys.executable, "-I", "-B", str(repo / "scripts" / "prose_check.py")]
    assert subprocess.run(run, capture_output=True, text=True).returncode == 0
    subprocess.run(git + ["add", "-f"] + names, check=True)
    r = subprocess.run(run, capture_output=True, text=True)
    assert r.returncode == 1
    for name in names:
        assert f"\n{name}:" in "\n" + r.stdout, name


def test_table_rows_are_prose(tmp_path):
    # the rows of a Markdown table are prose, its separator row is not
    assert check(tmp_path, "w.md", "| a | b |\n|---|---|\n| one; two | c |\n")[0] == 1
    assert check(tmp_path, "x.md", "| a | b |\n|---|---|\n| one | two |\n")[0] == 0
