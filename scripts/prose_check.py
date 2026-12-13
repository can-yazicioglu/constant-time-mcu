#!/usr/bin/env python3
"""Prose rules for this repository.

Prose is Markdown and plain text outside code, comments and docstrings in Python,
comments in C, linker scripts, assembly, shell scripts, Makefiles, YAML, TOML, .cfg,
.gitignore and lock files, comment strings in JSON configuration, the message, title and
abstract of the citation file and commit messages. Three rules:

1. No em dash and no en dash, anywhere.
2. No semicolon in prose. Code may use semicolons.
3. British spelling: common American forms are reported.

Text inside double quotes, inline code, code blocks and URLs is skipped, so
quoted paper titles keep their original spelling.

Usage:
  python3 -I scripts/prose_check.py                 check every tracked text file but
                                                    the cell logs (.jsonl) and the heat
                                                    map that recompute.py writes (.svg)
  python3 -I scripts/prose_check.py FILE ...        check the given files
  python3 -I scripts/prose_check.py --commits REV   check commit messages in REV
"""
import ast
import io
import json
import re
import subprocess
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DASHES = {"—": "em dash", "–": "en dash"}

AMERICAN = {
    "analyze": "analyse", "analyzed": "analysed", "analyzes": "analyses", "analyzing": "analysing",
    "optimize": "optimise", "optimized": "optimised", "optimizes": "optimises", "optimizing": "optimising",
    "optimization": "optimisation", "optimizations": "optimisations", "optimizer": "optimiser",
    "behavior": "behaviour", "behaviors": "behaviours", "color": "colour", "colors": "colours",
    "center": "centre", "centered": "centred", "modeling": "modelling", "modeled": "modelled",
    "labeled": "labelled", "labeling": "labelling", "favor": "favour", "honor": "honour",
    "initialize": "initialise", "initialized": "initialised", "summarize": "summarise",
    "summarized": "summarised", "recognize": "recognise", "recognized": "recognised",
    "recognizes": "recognises", "minimize": "minimise", "minimized": "minimised",
    "maximize": "maximise", "utilize": "utilise", "normalize": "normalise", "normalized": "normalised",
    "vectorize": "vectorise", "vectorized": "vectorised", "vectorization": "vectorisation",
    "randomize": "randomise", "randomized": "randomised", "emphasize": "emphasise",
    "characterize": "characterise", "characterized": "characterised", "categorize": "categorise",
    "organize": "organise", "organized": "organised", "specialize": "specialise",
    "prioritize": "prioritise", "serialize": "serialise", "serialized": "serialised",
    "parallelize": "parallelise", "parallelized": "parallelised", "catalog": "catalogue",
    "gray": "grey", "license": "licence (noun)", "licenses": "licences", "defense": "defence",
    "defenses": "defences", "artifact": "artefact", "artifacts": "artefacts",
}
AMERICAN = {k: v for k, v in AMERICAN.items() if v}
ALLOWED_PHRASES = ["MIT License", "LICENSE", "Apache License"]

SKIP_PATTERNS = [
    re.compile(r"```.*?```", re.S),          # code blocks
    re.compile(r"`[^`\n]*`"),                # inline code
    re.compile(r"\]\([^)]*\)"),              # link targets
    re.compile(r"https?://\S+"),             # URLs
    re.compile(r'"[^"\n]*"'),                # quoted text, e.g. titles
    re.compile(r"<!--.*?-->", re.S),         # HTML comments
]


def strip_skipped(text):
    for pat in SKIP_PATTERNS:
        text = pat.sub(lambda m: " " * len(m.group(0)) if "\n" not in m.group(0) else "\n" * m.group(0).count("\n"), text)
    return text


def python_prose(src):
    """Comments and docstrings of a Python file."""
    out = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.COMMENT:
                out.append((tok.start[0], tok.string))
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                doc = ast.get_docstring(node, clean=False)
                if doc and node.body:
                    out.append((node.body[0].lineno, doc))
    except (SyntaxError, tokenize.TokenError):
        out.append((1, src))
    return out


C_COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*", re.S)
ASM_COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*|(?<![\w$])[#@][^\n]*", re.S)
SH_COMMENT = re.compile(r"(?m)^\s*#[^!\n][^\n]*|(?<=\s)#\s[^\n]*")


def comments(regex, src):
    return [(src[: m.start()].count("\n") + 1, m.group(0)) for m in regex.finditer(src)]


def json_prose(src):
    out = []
    try:
        data = json.loads(src)
    except ValueError:
        return out

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("comment", "note", "description") and isinstance(v, str):
                    out.append((1, v))
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    walk(data)
    return out


def cff_prose(src):
    """The message, title and abstract of a citation file are prose. Its keys are a fixed
    schema, and its other values are names, identifiers, dates and keywords."""
    out = []
    for i, line in enumerate(src.splitlines(), 1):
        m = re.match(r'\s*(message|title|abstract):\s*"?(.*?)"?\s*$', line)
        if m:
            out.append((i, m.group(2)))
    return out


def prose_chunks(path, src):
    suffix = path.suffix.lower()
    if suffix == ".cff":
        return cff_prose(src)
    if suffix in (".md", ".txt") or path.name in ("LICENSE",):
        return [(1, src)]
    if suffix == ".py":
        return python_prose(src)
    if suffix in (".c", ".h", ".ld"):
        return comments(C_COMMENT, src)
    if suffix in (".s",):
        return comments(ASM_COMMENT, src)
    if suffix in (".sh", ".yml", ".yaml", ".toml", ".cfg", ".lock") or path.name in ("Makefile", ".gitignore"):
        return comments(SH_COMMENT, src)
    if suffix == ".json":
        return json_prose(src)
    return []


def check_text(label, start_line, text, problems, full_file_text=None):
    for i, line in enumerate(text.split("\n")):
        lineno = start_line + i
        for ch, name in DASHES.items():
            if ch in line:
                problems.append(f"{label}:{lineno}: {name}")
    cleaned = strip_skipped(text)
    for i, line in enumerate(cleaned.split("\n")):
        lineno = start_line + i
        if line.lstrip().startswith("|---"):
            continue
        if ";" in line:
            problems.append(f"{label}:{lineno}: semicolon in prose")
        probe = line
        for phrase in ALLOWED_PHRASES:
            probe = probe.replace(phrase, " ")
        for word in re.findall(r"[A-Za-z]+", probe):
            low = word.lower()
            if low in AMERICAN and word not in ("LICENSE",):
                problems.append(f"{label}:{lineno}: '{word}', British form '{AMERICAN[low]}'")


def tracked_files():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True)
    return [ROOT / p for p in out.stdout.split("\n") if p]


def main(argv):
    problems = []
    if argv[:1] == ["--commits"]:
        rev = argv[1] if len(argv) > 1 else "HEAD"
        out = subprocess.run(["git", "log", "--format=%H%n%B%n--END--", rev], cwd=ROOT, capture_output=True, text=True, check=True)
        for block in out.stdout.split("--END--"):
            lines = block.strip().split("\n")
            if not lines or not lines[0]:
                continue
            check_text(f"commit {lines[0][:10]}", 1, "\n".join(lines[1:]), problems)
    else:
        files = [Path(a).resolve() for a in argv] if argv else tracked_files()
        for path in files:
            if not path.is_file() or path.suffix.lower() in (".svg", ".png", ".jsonl"):
                continue
            try:
                src = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
            for start, chunk in prose_chunks(path, src):
                check_text(str(rel), start, chunk, problems)
    for p in problems:
        print(p)
    print(f"prose check: {'FAIL' if problems else 'PASS'} ({len(problems)} problems)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
