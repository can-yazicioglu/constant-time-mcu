#!/usr/bin/env python3
"""Checks behind scripts/gate.sh. One function per check, grouped by gate.

Each check returns (ok, detail). The runner prints PASS or FAIL per check and
appends a dated entry to docs/verification-log.md. A check is never weakened
to make it pass.
"""
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "docs" / "verification-log.md"
PY = sys.executable


def run(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def tracked(path):
    return run(["git", "ls-files", "--error-unmatch", path]).returncode == 0


# ---------------------------------------------------------------- gate 0

def g0_sources_marked():
    text = (ROOT / "docs" / "sources.md").read_text()
    sections = re.split(r"\n### ", text)[1:]
    missing = [s.split("\n")[0] for s in sections if not re.search(r"Mark: \*\*(read in full|read in part|not read)\*\*", s)]
    if not sections:
        return False, "no source sections"
    return not missing, f"{len(sections)} sources, unmarked: {missing or 'none'}"


def g0_background():
    text = (ROOT / "docs" / "background.md").read_text()
    need = ["## S1.", "## S2.", "## S3.", "## S4.", "## What this repository replicates and what it extends", "## Points this repository is unsure about"]
    absent = [n for n in need if n not in text]
    return not absent, f"missing: {absent or 'none'}"


def g0_expectations_committed():
    names = ["config/expected_controls.json", "config/expected_cases.json"]
    for n in names:
        json.loads((ROOT / n).read_text())
    untracked = [n for n in names if not tracked(n)]
    return not untracked, f"untracked: {untracked or 'none'}"


def g0_toolchains_pinned():
    """Every archive as fetched (TOOLCHAIN.json) and every pinned file, hashed again here:
    the clang of each release, the Ubuntu clang driver and its two LLVM libraries, the
    top-level headers of each compiler, the linker, the disassembler and the files of
    Valgrind that D3 runs."""
    sys.path.insert(0, str(ROOT))
    from ctmcu import toolchains
    cfg = json.loads((ROOT / "config" / "toolchains.json").read_text())["toolchains"]
    bad = []
    for name, tc in cfg.items():
        if tc["kind"] == "system":
            continue
        info = ROOT / "third_party" / "toolchains" / name / "TOOLCHAIN.json"
        if not info.exists() or json.loads(info.read_text())["archive_sha256"] != tc["sha256"]:
            bad.append(f"{name} archive")
    bad += toolchains.pin_problems()
    n = len(toolchains.pinned_files())
    # every file and header set that config/toolchains.json pins is among the checked ones
    tools = json.loads((ROOT / "config" / "toolchains.json").read_text())["tools"]
    want = sum(2 + (len(tc["libraries"]) if tc["kind"] == "system" else 0) for tc in cfg.values()) + len(tools)
    if n != want:
        bad.append(f"{n} pinned files checked, the configuration has {want}")
    return not bad, f"{len(cfg)} toolchains, {n} pinned files and header sets, not matching: {bad or 'none'}"


def g0_sources_pinned():
    cfg = json.loads((ROOT / "config" / "sources.json").read_text())
    bad = []
    for name, spec in cfg["kyber"].items():
        for rel, digest in spec["files"].items():
            p = ROOT / "third_party" / "sources" / name / rel
            if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
                bad.append(f"{name}/{rel}")
    for name, spec in cfg["barriers"].items():
        p = ROOT / "third_party" / "sources" / "barriers" / name / Path(spec["url"]).name
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != spec["sha256"]:
            bad.append(name)
    return not bad, f"not matching: {bad or 'none'}"


def g0_prose():
    r = run([PY, "-I", "-B", "scripts/prose_check.py"])
    return r.returncode == 0, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()


# ---------------------------------------------------------------- gate 1

PLANTED_PREDICTIONS = {
    "P01": "controls_verdicts", "P02": "controls_verdicts", "P03": "controls_outputs",
    "P04": "controls_outputs", "P05": "controls_outputs", "P06": "controls_outputs",
    "P07": "controls_d2", "P08": "controls_d2", "P09": "smoke_flags", "P10": "controls_verdicts",
    "P11": "controls_outputs", "P12": "determinism", "P13": "literal_pool",
    "P17": "controls_d3", "P18": "isa_m0plus", "P19": "globalisel_fallback_seen", "P20": "smoke_flags",
    "P21": "undecodable_code",
    "P22": "d3_other_errors",
    "P23": "d3_other_errors",
    "P24": "d3_wrong_outputs",
    "P25": "d3_clean_environment",
    "P26": "d3_clean_environment",
    "P27": "d3_other_errors",
    "P28": "d3_other_errors",
    "P29": "globalisel_fallback_seen",
    "P30": ("smoke_flags", "d3_clean_environment"),
    "P31": "d3_clean_environment",
    "P32": "isa_m0plus",
    "P33": "d3_wrong_outputs",
    "P34": "controls_outputs",
}


def _selftest(names, plant=None):
    import os
    env = dict(os.environ)
    env.pop("CTMCU_PLANT", None)
    if plant:
        env["CTMCU_PLANT"] = plant
    return subprocess.run([PY, "-I", "-B", "scripts/ctm.py", "selftest", *names], cwd=ROOT, capture_output=True,
                          text=True, env=env)


def _selftest_names():
    sys.path.insert(0, str(ROOT))
    from ctmcu import selftest
    return list(selftest.CHECKS)


# The self-tests that gate 1 expects, kept here apart from ctmcu/selftest.py, so that a
# self-test removed there fails this gate.
SELFTESTS = ["controls_verdicts", "controls_outputs", "controls_d2", "controls_d3", "smoke_flags", "smoke_outputs",
             "determinism", "it_normalisation_needed", "isa_m0plus", "m0_model_runs_it", "globalisel_fallback_seen",
             "undecodable_code", "d3_other_errors", "d3_clean_environment", "d3_wrong_outputs", "literal_pool"]


def g1_selftest():
    r = _selftest([])
    names = _selftest_names()
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(("PASS", "FAIL"))]
    fails = [ln[:120] for ln in lines if ln.startswith("FAIL")]
    ran = [ln.split()[1].rstrip(":") for ln in lines]
    ok = r.returncode == 0 and ran == names and sorted(ran) == sorted(SELFTESTS)
    return ok, f"{len(lines)} of {len(SELFTESTS)} checks, failing: {fails or 'none'}"


# The faults of the recompute scripts, and the checks of gates 2 to 4 that plant them.
RECOMPUTE_FAULTS = {"P14": "g2_recompute_planted", "P15": "g3_recompute_planted", "P16": "g4_recompute_planted"}


def _planted_by(check):
    """The fault that a gate check plants: the constant first argument of _recompute_caught,
    when the check does nothing but return the result of that call. A fault named only in a
    comment, in a message or in another call plants nothing, and neither does a check that
    returns something else."""
    import ast
    import inspect
    import textwrap
    body = ast.parse(textwrap.dedent(inspect.getsource(check))).body[0].body
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        body = body[1:]    # the docstring
    call = body[0].value if len(body) == 1 and isinstance(body[0], ast.Return) else None
    if (isinstance(call, ast.Call) and getattr(call.func, "id", getattr(call.func, "attr", None)) == "_recompute_caught"
            and call.args and isinstance(call.args[0], ast.Constant)):
        return {call.args[0].value}
    return set()


def planted_fault_problems():
    """The predictions of gate 1 and the recompute faults must name every fault of
    ctmcu/plant.py, each recompute fault must be planted by a check that a gate runs, and
    the code must read exactly these faults."""
    sys.path.insert(0, str(ROOT))
    from ctmcu.plant import FAULTS
    problems = []
    listed = set(PLANTED_PREDICTIONS) | set(RECOMPUTE_FAULTS)
    if listed != set(FAULTS):
        problems.append(f"predicted faults and ctmcu/plant.py differ: {sorted(listed ^ set(FAULTS))}")
    in_gates = {check.__name__ for checks in GATES.values() for check in checks}
    unplanted = [f"{fault} ({name})" for fault, name in RECOMPUTE_FAULTS.items()
                 if name not in in_gates or fault not in _planted_by(globals()[name])]
    if unplanted:
        problems.append(f"recompute faults that no gate plants: {unplanted}")
    in_code = set()
    for path in sorted((ROOT / "ctmcu").glob("*.py")) + sorted((ROOT / "scripts").glob("*.py")):
        text = path.read_text()
        in_code |= set(re.findall(r'planted\("(P\d+)"\)', text))
        in_code |= set(re.findall(r'CTMCU_PLANT"\) == "(P\d+)"', text))
    if in_code != set(FAULTS):
        problems.append(f"faults in the code and in ctmcu/plant.py differ: {sorted(in_code ^ set(FAULTS))}")
    return problems


def g1_planted_faults():
    """Each fault must make its predicted check fail with a detection message, not with an
    error inside the check, and the predicted check must exist. The predictions must cover
    every fault of ctmcu/plant.py (planted_fault_problems)."""
    names, missed = _selftest_names(), planted_fault_problems()
    for fault, checks in PLANTED_PREDICTIONS.items():
        # a fault that more than one check must catch names them all
        for check in (checks,) if isinstance(checks, str) else checks:
            r = _selftest([check], plant=fault)
            line = next((ln for ln in r.stdout.splitlines() if ln.startswith(("PASS", "FAIL"))), "")
            if check not in names:
                missed.append(f"{fault}: no check {check}")
            elif r.returncode == 0 or not line.startswith(f"FAIL {check}") or "error:" in line:
                missed.append(f"{fault} not caught by {check}: {line[:100] or r.stderr[-100:]}")
    return not missed, f"{len(PLANTED_PREDICTIONS)} faults, each failing its predicted check: {missed or 'all caught'}"


def g1_unit_tests():
    r = run([PY, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"])
    last = (r.stdout.strip().splitlines() or ["no output"])[-1]
    return r.returncode == 0, last


def g1_lint():
    ruff = ROOT / ".venv" / "bin" / "ruff"
    r = run([str(ruff), "check", "--no-cache", "ctmcu", "scripts", "tests", "--select", "E,F,W", "--ignore", "E501"])
    return r.returncode == 0, (r.stdout.strip().splitlines() or ["no output"])[-1]


def g1_prose():
    return g0_prose()


# ---------------------------------------------------------------- gate 2

def _recompute_caught(fault, sign, what):
    """Run the recompute check with `fault` planted: it must fail and print `sign`."""
    r = _recompute(plant=fault)
    ok = r.returncode != 0 and sign in r.stdout
    return ok, f"planted {what} {fault} " + ("caught" if ok else "NOT caught")


def _recompute(check=True, plant=None):
    import os
    env = dict(os.environ)
    env.pop("CTMCU_PLANT", None)
    if plant:
        env["CTMCU_PLANT"] = plant
    args = [PY, "-I", "-B", "scripts/recompute.py"] + (["--check"] if check else [])
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, env=env)


def _rq2_records():
    path = ROOT / "results" / "cells.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def _harness_version():
    return re.search(r'HARNESS_VERSION = "([^"]+)"', (ROOT / "ctmcu" / "__init__.py").read_text()).group(1)


def _stale(recs):
    """Cells that an older harness version produced."""
    version = _harness_version()
    return [x for x in recs if x.get("harness") != version]


def _spec_ids(specs_function):
    """The cell ids that the matrix specifies, from matrix.<specs_function>()."""
    r = run([PY, "-I", "-B", "-c", "import json, sys; sys.path.insert(0, '.'); from ctmcu import cell, matrix; "
                             f"print(json.dumps(sorted(cell.cell_id(s) for s in matrix.{specs_function}())))"])
    return set(json.loads(r.stdout)) if r.returncode == 0 else set()


def _d1_bad(recs):
    """Cells with wrong D1 outputs, a run without a checked output, a faulting run or a D1
    error, read from the fields themselves and not from `valid`."""
    return [x for x in recs if x.get("output_mismatches") or x.get("d1_errors") or x.get("d1") == "error"
            or not x.get("outputs_checked") or x.get("outputs_checked") != x.get("d1_runs")]


def g2_matrix_complete_and_valid():
    r = _recompute()
    tail = (r.stdout.strip().splitlines() or ["no output"])
    recs = _rq2_records()
    want = _spec_ids("rq2_specs")
    same = {x["cell_id"] for x in recs} == want and len(recs) == len(want)
    bad = [x for x in recs if not x.get("valid")] + _d1_bad(recs)
    stale = _stale(recs)
    return r.returncode == 0 and same and not bad and not stale, (
        f"{len(recs)} of {len(want)} cells, the cells of the matrix: {same}, invalid or with wrong D1 outputs "
        f"{len(bad)}, from an older harness {len(stale)}, recompute: {tail[-1]}")


def g2_d1_d2_consistent():
    bad = [x for x in _rq2_records() if not x.get("consistent")]
    return not bad, f"inconsistent cells: {len(bad)}"


def g2_real_flags():
    recs = _rq2_records()
    bad = [x for x in recs if not x.get("cc1_checked")]
    isa = [x for x in recs if x.get("isa_problems")]
    return not bad and not isa, f"cells with unexpected cc1 options: {len(bad)}, with ISA problems: {len(isa)}"


def g2_two_runs_identical():
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "second.jsonl"
        r1 = run([PY, "-I", "-B", "scripts/ctm.py", "matrix", "rq2", "--budget", "1000", "--out", str(out)])
        if r1.returncode != 0:
            return False, r1.stdout[-300:] + r1.stderr[-300:]
        r2 = run([PY, "-I", "-B", "scripts/ctm.py", "compare", "rq2", "results/cells.jsonl", str(out)])
    return r2.returncode == 0, (r2.stdout.strip().splitlines() or ["no output"])[-1]


def g2_recompute_planted():
    return _recompute_caught("P14", "docs/results/rq2.md differs from the log", "miscount")


# ---------------------------------------------------------------- gate 3

def _rq1_records():
    path = ROOT / "results" / "cases.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []


def _recompute_more():
    sys.path.insert(0, str(ROOT / "scripts"))
    import recompute_more
    return recompute_more


def g3_cases_complete_and_valid():
    recs = _rq1_records()
    want = _spec_ids("case_specs")
    same = {x["cell_id"] for x in recs} == want and len(recs) == len(want)
    bad = [x for x in recs if not x.get("valid") or x.get("d3_output_mismatches") or x.get("d3") == "error"] + _d1_bad(recs)
    stale = _stale(recs)
    return same and not bad and not stale, (f"{len(recs)} of {len(want)} cells, the cells of the matrix: {same}, "
                                            f"invalid or with wrong outputs: {len(bad)}, from an older harness: "
                                            f"{len(stale)}")


def g3_consistent_and_real_flags():
    recs = _rq1_records()
    inc = [x for x in recs if not x.get("consistent")]
    cc1 = [x for x in recs if not x.get("cc1_checked") or x.get("cc1_problems")]
    isa = [x for x in recs if x.get("isa_problems")]
    gis = [x for x in recs if x.get("globalisel_fallback")]
    other = [x for x in recs if x.get("globalisel_fallback_functions") and not x.get("globalisel_fallback")]
    ok = bool(recs) and not (inc or cc1 or isa or gis)
    return ok, (f"D1 and D2 inconsistent: {len(inc)}, unexpected cc1 options: {len(cc1)}, ISA problems: {len(isa)}, "
                f"function under test or a function it reaches through calls built by the GlobalISel fallback: {len(gis)}, "
                f"cells where only other functions fell back: {len(other)}")


def g3_expectations():
    groups = _recompute_more().by_status(ROOT)
    done, differs = groups.get("reproduced", []), groups.get("differs", [])
    return bool(done) and not differs, (f"reproduced: {', '.join(done) or 'none'}, differs: {', '.join(differs) or 'none'}, "
                                        f"without expectation: {', '.join(groups.get('no expectation', [])) or 'none'}")


def g3_d1_d3_agree():
    x86 = [x for x in _rq1_records() if x["profile"] == "x86_64"]
    bad = [x for x in x86 if (x.get("d1"), x.get("d3")) not in (("violation", "flagged"), ("clean", "clean"))
           or x.get("d3_runs") != x.get("d1_runs")]
    return bool(x86) and not bad, f"{len(x86)} x86-64 cells, D1 and D3 disagree in {len(bad)}"


def g3_no_private_finding():
    post = [x for x in _rq1_records() if x["code"] == "kyber-9b8d306"]
    bad = [x for x in post if x.get("d1") != "clean" or x.get("d3") == "flagged"]
    return bool(post) and not bad, f"{len(post)} post-fix cells, not clean: {len(bad)}"


def g3_two_runs_identical():
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "second.jsonl"
        r1 = run([PY, "-I", "-B", "scripts/ctm.py", "matrix", "rq1", "--budget", "1000", "--out", str(out)])
        if r1.returncode != 0:
            return False, r1.stdout[-300:] + r1.stderr[-300:]
        r2 = run([PY, "-I", "-B", "scripts/ctm.py", "compare", "rq1", "results/cases.jsonl", str(out)])
    return r2.returncode == 0, (r2.stdout.strip().splitlines() or ["no output"])[-1]


def g3_recompute_planted():
    return _recompute_caught("P15", "README.md: claim rq1_reproduced shows", "misreading")


# ---------------------------------------------------------------- gate 4

def _rq3_records():
    path = ROOT / "results" / "protections.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []


def _key(r):
    return (r["function"], r["profile"], r["compiler"], r["level"])


def g4_protections_complete_and_valid():
    v = _recompute_more().stats(ROOT)
    recs = _rq3_records()
    want = _spec_ids("rq3_specs")
    same = {x["cell_id"] for x in recs} == want and len(recs) == len(want)
    bad = [x for x in recs if not x.get("valid") or not x.get("consistent") or x.get("isa_problems")
           or not x.get("cc1_checked")] + _d1_bad(recs)
    stale = _stale(recs)
    ok = v["rq3_present"] == v["rq3_expected_cells"] == len(recs) and same and not bad and not stale
    return ok, (f"{len(recs)} of {v['rq3_expected_cells']} cells, the cells of the matrix: {same}, invalid, "
                f"inconsistent, with unexpected flags or wrong D1 outputs: {len(bad)}, from an older harness: "
                f"{len(stale)}")


def g4_functions_are_the_breaking_ones():
    m = json.loads((ROOT / "config" / "matrix.json").read_text())
    cells = _rq2_records()
    broke = [f for f in m["rq2"]["functions"] if any(c["function"] == f and c.get("d1") == "violation" for c in cells)]
    return broke == m["rq3"]["functions"], f"RQ2 functions with a violation: {len(broke)}, RQ3 functions: {len(m['rq3']['functions'])}"


# Written out here again, independently of ctmcu/cell.py, from docs/background.md.
FLAG_OPTIONS = {"flags_gm": ["--disable-cgp-select2branch=true", "--unswitch-threshold=1"],
                "flags_gm_ctgrep": ["--disable-cgp-select2branch=true", "--unswitch-threshold=1",
                                    "--disable-select-optimize=true", "--fast-isel=false"]}
DEFINES = {"asm_barrier": "CTM_VARIANT_ASM", "asm_volatile_barrier": "CTM_VARIANT_ASM_VOLATILE",
           "volatile_barrier": "CTM_VARIANT_VOLATILE"}
# the -mllvm option that clang 15.0.6 adds to every cc1 line by itself
BENIGN_MLLVM = ("-treat-scalable-fixed-error-as-warning",)


def g4_variants_reach_the_compiler():
    bad = []
    for x in _rq3_records():
        cc1 = x.get("cc1_codegen") or []
        mllvm = [cc1[i + 1] for i, a in enumerate(cc1) if a == "-mllvm" and i + 1 < len(cc1)]
        defines = [cc1[i + 1] for i, a in enumerate(cc1) if a == "-D" and i + 1 < len(cc1)]
        want = FLAG_OPTIONS.get(x["variant"], [])
        # exactly the options of the variant, none for a barrier, apart from the benign option
        # in the cells of clang 15.0.6
        benign = BENIGN_MLLVM if x.get("compiler") == "llvm-15.0.6" else ()
        if sorted(o for o in mllvm if o not in benign) != sorted(want) or (want and "-vectorize-loops" in cc1):
            bad.append(x["cell_id"])
        if [d for d in defines if d.startswith("CTM_VARIANT")] != ([DEFINES[x["variant"]]] if x["variant"] in DEFINES else []):
            bad.append(x["cell_id"])
    return not bad, f"cells whose cc1 line lacks an intended option or define, or has an extra one: {len(bad)}"


def g4_volatile_barrier_changes_code():
    plain = {_key(r): r for r in _rq2_records()}
    vol = [x for x in _rq3_records() if x["variant"] == "volatile_barrier"]
    same = [x for x in vol if x.get("object_sha256") == plain[_key(x)].get("object_sha256")]
    return bool(vol) and not same, f"volatile barrier cells with the same object code as plain: {len(same)} of {len(vol)}"


def g4_two_runs_identical():
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "second.jsonl"
        r1 = run([PY, "-I", "-B", "scripts/ctm.py", "matrix", "rq3", "--budget", "1000", "--out", str(out)])
        if r1.returncode != 0:
            return False, r1.stdout[-300:] + r1.stderr[-300:]
        r2 = run([PY, "-I", "-B", "scripts/ctm.py", "compare", "rq3", "results/protections.jsonl", str(out)])
    return r2.returncode == 0, (r2.stdout.strip().splitlines() or ["no output"])[-1]


def g4_recompute_planted():
    return _recompute_caught("P16", "README.md: claim rq3_violations_plain shows", "miscount")


# ---------------------------------------------------------------- gate 6

DOCS = ["README.md", "docs/primer.md", "docs/background.md", "docs/sources.md", "docs/verification-log.md",
        "docs/review.md", "docs/claims.md", "docs/primer-listings.txt", "CITATION.cff", "LICENSE",
        "requirements.lock", "Makefile", ".github/workflows/ci.yml"]
README_HEADINGS = ["## Main result", "## Quick start", "## Replication", "## Protections and their cost",
                   "## How it works", "## Limitations", "## Reproduce everything", "## Repository layout",
                   "## References", "## Licence"]


def g6_docs_present():
    missing = [d for d in DOCS if not (ROOT / d).exists()]
    cff = (ROOT / "CITATION.cff").read_text() if (ROOT / "CITATION.cff").exists() else ""
    lic = (ROOT / "LICENSE").read_text() if (ROOT / "LICENSE").exists() else ""
    if "0009-0002-5685-7479" not in cff:
        missing.append("ORCID in CITATION.cff")
    if not lic.startswith("MIT License"):
        missing.append("MIT text in LICENSE")
    return not missing, f"missing: {missing or 'none'}"


def g6_readme_structure():
    text = (ROOT / "README.md").read_text()
    absent = [h for h in README_HEADINGS if h not in text]
    if "It contains no timing measurement, no attack and no key recovery." not in text:
        absent.append("detection-only statement")
    if "docs/figures/rq2_heatmap.svg" not in text:
        absent.append("heat map")
    return not absent, f"missing: {absent or 'none'}"


def g6_claims_table_covers_markers():
    claims = (ROOT / "docs" / "claims.md").read_text()
    patterns = [re.compile("^" + re.sub(r"<[^>]+>|\\\*", ".*", re.escape(tok)) + "$")
                for tok in re.findall(r"`([^`]+)`", claims)]
    keys = set(re.findall(r"<!--c:([A-Za-z0-9_.\-]+)-->", (ROOT / "README.md").read_text()))
    uncovered = sorted(k for k in keys if not any(p.match(k) for p in patterns))
    return bool(keys) and not uncovered, f"{len(keys)} README claim keys, not named in docs/claims.md: {uncovered or 'none'}"


def g6_links():
    broken = []
    for path in [ROOT / "README.md"] + sorted((ROOT / "docs").glob("*.md")):
        for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", path.read_text()):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if not (path.parent / target).resolve().exists():
                broken.append(f"{path.name}: {target}")
    return not broken, f"broken relative links: {broken or 'none'}"


def g6_primer_listing():
    r = run([PY, "-I", "-B", "scripts/primer_listing.py", "--check"])
    return r.returncode == 0, (r.stdout.strip().splitlines() or ["no output"])[-1]


def g6_ci_checks():
    r = run([PY, "-I", "-B", "scripts/ci_check.py"])
    return r.returncode == 0, (r.stdout.strip().splitlines() or ["no output"])[-1]


GATES = {
    "0": [g0_sources_marked, g0_background, g0_expectations_committed, g0_toolchains_pinned, g0_sources_pinned, g0_prose],
    "1": [g1_selftest, g1_planted_faults, g1_unit_tests, g1_lint, g1_prose],
    "2": [g2_matrix_complete_and_valid, g2_d1_d2_consistent, g2_real_flags, g2_two_runs_identical,
          g2_recompute_planted, g1_selftest, g1_unit_tests, g1_lint, g1_prose],
    "3": [g3_cases_complete_and_valid, g3_consistent_and_real_flags, g3_expectations, g3_d1_d3_agree,
          g3_no_private_finding, g3_two_runs_identical, g3_recompute_planted, g2_matrix_complete_and_valid,
          g2_d1_d2_consistent, g2_real_flags, g2_recompute_planted, g1_selftest, g1_planted_faults,
          g1_unit_tests, g1_lint, g1_prose],
    "4": [g4_protections_complete_and_valid, g4_functions_are_the_breaking_ones, g4_variants_reach_the_compiler,
          g4_volatile_barrier_changes_code, g4_two_runs_identical, g4_recompute_planted,
          g3_cases_complete_and_valid, g3_consistent_and_real_flags, g3_expectations, g3_d1_d3_agree,
          g3_no_private_finding, g3_two_runs_identical, g3_recompute_planted,
          g2_matrix_complete_and_valid, g2_d1_d2_consistent, g2_real_flags, g2_two_runs_identical,
          g2_recompute_planted, g1_selftest, g1_planted_faults, g1_unit_tests, g1_lint, g1_prose],
    "6": [g6_docs_present, g6_readme_structure, g6_claims_table_covers_markers, g6_links, g6_primer_listing,
          g6_ci_checks, g2_matrix_complete_and_valid, g1_unit_tests, g1_lint, g1_prose],
}


def main(argv):
    gate = argv[0] if argv else ""
    if gate not in GATES:
        print(f"unknown gate {gate!r}, known: {sorted(GATES)}")
        return 2
    results = []
    for check in GATES[gate]:
        try:
            ok, detail = check()
        except Exception as exc:  # a crash is a failure, never a pass
            ok, detail = False, f"error: {exc!r}"
        results.append((check.__name__, ok, detail))
        print(f"{'PASS' if ok else 'FAIL'} {check.__name__}: {detail}")
    passed = all(ok for _, ok, _ in results)
    head = run(["git", "rev-parse", "--short", "HEAD"]).stdout.strip() or "no commit yet"
    changed = sorted(line[3:] for line in run(["git", "status", "--porcelain"]).stdout.splitlines() if line.strip())
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    noun = "file differs" if len(changed) == 1 else "files differ"
    state = (f"{len(changed)} {noun} from that commit: {', '.join(changed[:8])}"
             + (", ..." if len(changed) > 8 else "") + ".") if changed else "The working tree matched that commit."
    entry = [f"\n## Gate {gate}, {stamp}, {'PASS' if passed else 'FAIL'}", f"Commit before this run: {head}. {state}", ""]
    entry += [f"- {'PASS' if ok else 'FAIL'} `{name}`: {detail}" for name, ok, detail in results]
    if not LOG.exists():
        LOG.write_text("# Verification log\n\nOne entry per run of `scripts/gate.sh`, appended by the script. Entries are never edited afterwards.\n")
    with LOG.open("a") as f:
        f.write("\n".join(entry) + "\n")
    print(f"gate {gate}: {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
