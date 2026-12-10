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
    cfg = json.loads((ROOT / "config" / "toolchains.json").read_text())["toolchains"]
    bad = []
    for name, tc in cfg.items():
        if tc["kind"] == "system":
            p = Path(tc["path"])
            if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != tc["sha256"]:
                bad.append(name)
            continue
        info = ROOT / "third_party" / "toolchains" / name / "TOOLCHAIN.json"
        if not info.exists() or json.loads(info.read_text())["archive_sha256"] != tc["sha256"]:
            bad.append(name)
    return not bad, f"{len(cfg)} toolchains, not matching: {bad or 'none'}"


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
    r = run([PY, "-I", "scripts/prose_check.py"])
    return r.returncode == 0, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()


# ---------------------------------------------------------------- gate 1

PLANTED_PREDICTIONS = {
    "P01": "controls_verdicts", "P02": "controls_verdicts", "P03": "controls_outputs",
    "P04": "controls_outputs", "P05": "controls_outputs", "P06": "controls_outputs",
    "P07": "controls_d2", "P08": "controls_d2", "P09": "smoke_flags", "P10": "controls_verdicts",
    "P11": "controls_outputs", "P12": "determinism", "P13": "literal_pool",
}


def _selftest(names, plant=None):
    import os
    env = dict(os.environ)
    env.pop("CTMCU_PLANT", None)
    if plant:
        env["CTMCU_PLANT"] = plant
    return subprocess.run([PY, "-I", "scripts/ctm.py", "selftest", *names], cwd=ROOT, capture_output=True,
                          text=True, env=env)


def g1_selftest():
    r = _selftest([])
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith(("PASS", "FAIL"))]
    fails = [ln[:120] for ln in lines if ln.startswith("FAIL")]
    return r.returncode == 0 and len(lines) >= 10, f"{len(lines)} checks, failing: {fails or 'none'}"


def g1_planted_faults():
    missed = []
    for fault, check in PLANTED_PREDICTIONS.items():
        r = _selftest([check], plant=fault)
        if r.returncode == 0:
            missed.append(f"{fault} not caught by {check}")
    return not missed, f"{len(PLANTED_PREDICTIONS)} faults, each failing its predicted check: {missed or 'all caught'}"


def g1_unit_tests():
    r = run([PY, "-m", "pytest", "-q", "tests"])
    last = (r.stdout.strip().splitlines() or ["no output"])[-1]
    return r.returncode == 0, last


def g1_lint():
    ruff = ROOT / ".venv" / "bin" / "ruff"
    r = run([str(ruff), "check", "ctmcu", "scripts", "tests", "--select", "E,F,W", "--ignore", "E501"])
    return r.returncode == 0, (r.stdout.strip().splitlines() or ["no output"])[-1]


def g1_prose():
    return g0_prose()


# ---------------------------------------------------------------- gate 2

def _recompute(check=True, plant=None):
    import os
    env = dict(os.environ)
    env.pop("CTMCU_PLANT", None)
    if plant:
        env["CTMCU_PLANT"] = plant
    args = [PY, "-I", "scripts/recompute.py"] + (["--check"] if check else [])
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, env=env)


def _rq2_records():
    path = ROOT / "results" / "cells.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def g2_matrix_complete_and_valid():
    r = _recompute()
    tail = (r.stdout.strip().splitlines() or ["no output"])
    recs = _rq2_records()
    bad = [x for x in recs if not x.get("valid")]
    return r.returncode == 0 and not bad, f"{len(recs)} cells, invalid {len(bad)}, recompute: {tail[-1]}"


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
        r1 = run([PY, "-I", "scripts/ctm.py", "matrix", "rq2", "--budget", "1000", "--out", str(out)])
        if r1.returncode != 0:
            return False, r1.stdout[-300:] + r1.stderr[-300:]
        r2 = run([PY, "-I", "scripts/ctm.py", "compare", "rq2", "results/cells.jsonl", str(out)])
    return r2.returncode == 0, (r2.stdout.strip().splitlines() or ["no output"])[-1]


def g2_recompute_planted():
    r = _recompute(plant="P14")
    return r.returncode != 0, "planted miscount P14 " + ("caught" if r.returncode != 0 else "NOT caught")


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
    r = run([PY, "-I", "-c", "import sys; sys.path.insert(0, '.'); from ctmcu import matrix; "
                             "print(len(matrix.case_specs()))"])
    want = int(r.stdout.strip() or -1)
    bad = [x for x in recs if not x.get("valid") or x.get("output_mismatches") or x.get("d3_output_mismatches")]
    return len(recs) == want and not bad, f"{len(recs)} of {want} cells, invalid or with wrong outputs: {len(bad)}"


def g3_consistent_and_real_flags():
    recs = _rq1_records()
    inc = [x for x in recs if not x.get("consistent")]
    cc1 = [x for x in recs if not x.get("cc1_checked") or x.get("cc1_problems")]
    isa = [x for x in recs if x.get("isa_problems")]
    gis = [x for x in recs if x.get("globalisel_fallback")]
    ok = bool(recs) and not (inc or cc1 or isa or gis)
    return ok, (f"D1 and D2 inconsistent: {len(inc)}, unexpected cc1 options: {len(cc1)}, ISA problems: {len(isa)}, "
                f"GlobalISel fallbacks: {len(gis)}")


def g3_expectations():
    groups = _recompute_more().by_status(ROOT)
    done, differs = groups.get("reproduced", []), groups.get("differs", [])
    return bool(done) and not differs, (f"reproduced: {', '.join(done) or 'none'}, differs: {', '.join(differs) or 'none'}, "
                                        f"without expectation: {', '.join(groups.get('no expectation', [])) or 'none'}")


def g3_d1_d3_agree():
    x86 = [x for x in _rq1_records() if x["profile"] == "x86_64"]
    bad = [x for x in x86 if (x.get("d1") == "violation") != (x.get("d3") == "flagged")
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
        r1 = run([PY, "-I", "scripts/ctm.py", "matrix", "rq1", "--budget", "1000", "--out", str(out)])
        if r1.returncode != 0:
            return False, r1.stdout[-300:] + r1.stderr[-300:]
        r2 = run([PY, "-I", "scripts/ctm.py", "compare", "rq1", "results/cases.jsonl", str(out)])
    return r2.returncode == 0, (r2.stdout.strip().splitlines() or ["no output"])[-1]


def g3_recompute_planted():
    r = _recompute(plant="P15")
    return r.returncode != 0, "planted misreading P15 " + ("caught" if r.returncode != 0 else "NOT caught")


GATES = {
    "0": [g0_sources_marked, g0_background, g0_expectations_committed, g0_toolchains_pinned, g0_sources_pinned, g0_prose],
    "1": [g1_selftest, g1_planted_faults, g1_unit_tests, g1_lint, g1_prose],
    "2": [g2_matrix_complete_and_valid, g2_d1_d2_consistent, g2_real_flags, g2_two_runs_identical,
          g2_recompute_planted, g1_selftest, g1_unit_tests, g1_lint, g1_prose],
    "3": [g3_cases_complete_and_valid, g3_consistent_and_real_flags, g3_expectations, g3_d1_d3_agree,
          g3_no_private_finding, g3_two_runs_identical, g3_recompute_planted, g2_matrix_complete_and_valid,
          g2_d1_d2_consistent, g2_real_flags, g2_recompute_planted, g1_selftest, g1_planted_faults,
          g1_unit_tests, g1_lint, g1_prose],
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
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    entry = [f"\n## Gate {gate}, {stamp}, {'PASS' if passed else 'FAIL'}", f"Commit before this run: {head}.", ""]
    entry += [f"- {'PASS' if ok else 'FAIL'} `{name}`: {detail}" for name, ok, detail in results]
    if not LOG.exists():
        LOG.write_text("# Verification log\n\nOne entry per run of `scripts/gate.sh`, appended by the script. Entries are never edited afterwards.\n")
    with LOG.open("a") as f:
        f.write("\n".join(entry) + "\n")
    print(f"gate {gate}: {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
