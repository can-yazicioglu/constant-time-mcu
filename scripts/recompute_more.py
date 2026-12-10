"""RQ1 tables and claims, recomputed from the raw cell logs with the standard library only.

Called by scripts/recompute.py. Like that script it reads only results/*.jsonl and
config/*.json, and it does not import the harness.
"""
import json
import os
from collections import Counter, defaultdict

PROFILE_LABEL = {"m0plus": "Cortex-M0+", "m4": "Cortex-M4", "m33": "Cortex-M33", "rv32imc": "RV32IMC",
                 "x86_64": "x86-64", "rv64": "RV64IMAC"}
COMPILER_LABEL = {"llvm-15.0.6": "clang 15.0.6", "llvm-17.0.6": "clang 17.0.6",
                  "ubuntu-clang-18.1.3": "clang 18.1.3 (Ubuntu)", "llvm-23.1.7": "clang 23.1.7"}
PRE, POST = "kyber-b628ba7", "kyber-9b8d306"
MIRROR = "ct_frommsg_bits"


def _load(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _key(code, profile, compiler, flags):
    return (code, profile, compiler, tuple(flags))


def _index(records):
    out = {}
    for r in records:
        out[_key(r["code"], r["profile"], r["compiler"], [r["level"]] + list(r.get("extra") or []))] = r
    return out


def _cond_branches(entries):
    return [e for e in entries if e.endswith("[cond_branch]")]


def _flags_text(flags):
    return " ".join(f"`{f}`" for f in flags)


def evaluate(expectations, index):
    """One row per expectation: the cells it covers, what they show, and whether that matches."""
    rows = []
    for e in expectations:
        cells, missing = [], 0
        for comp in e["compilers"]:
            for flags in e["flags"]:
                r = index.get(_key(e["code"], e["profile"], comp, flags))
                if r is None:
                    missing += 1
                else:
                    cells.append(r)
        n = len(cells)
        d1 = Counter(r.get("d1") for r in cells)
        parts = ["D1 " + ", ".join(f"{word} in {count} of {n}" for word, count in sorted(d1.items()))]
        ok = missing == 0 and n > 0 and all(r.get("valid") and r.get("consistent") for r in cells)
        if e["d1"] in ("violation", "clean"):
            ok = ok and d1.get(e["d1"], 0) == n
        if "d3" in e:
            d3 = Counter(r.get("d3") for r in cells)
            parts.append("D3 " + ", ".join(f"{word} in {count} of {n}" for word, count in sorted(d3.items())))
            ok = ok and d3.get(e["d3"], 0) == n
        if e.get("d2_conditional_branch_present"):
            listed = [len(_cond_branches(r.get("d2_candidates", []))) for r in cells]
            unrun = [len(_cond_branches(r.get("d2_not_executed", []))) for r in cells]
            parts.append(f"D2 lists {min(listed)} to {max(listed)} conditional branches per cell, "
                         f"{min(unrun)} to {max(unrun)} of them never executed in the D1 runs")
            ok = ok and min(listed) > 0
        if e["d1"] == "none":
            status = "no expectation"
        else:
            status = "reproduced" if ok else "differs"
        rows.append({"id": e["id"], "expectation": e, "cells": n, "missing": missing,
                     "observed": ", ".join(parts), "status": status})
    if os.environ.get("CTMCU_PLANT") == "P15" and rows:   # planted fault: misread the first expectation
        rows[0]["status"] = "differs" if rows[0]["status"] == "reproduced" else "reproduced"
    return rows


def outputs(root):
    cases = _load(root / "results" / "cases.jsonl")
    cells = _load(root / "results" / "cells.jsonl")
    exp = json.loads((root / "config" / "expected_cases.json").read_text())
    matrix = json.loads((root / "config" / "matrix.json").read_text())["rq2"]
    index = _index(cases)
    rows = evaluate(exp["expectations"], index)

    x86 = [r for r in cases if r["profile"] == "x86_64"]
    agree = sum(1 for r in x86 if (r.get("d1") == "violation") == (r.get("d3") == "flagged"))
    post = [r for r in cases if r["code"] == POST]
    mcu = [r for r in cases if r["profile"] in matrix["profiles"]]

    mirror = {(r["profile"], r["compiler"], r["level"]): r.get("d1") for r in cells
              if r.get("function") == MIRROR and r.get("variant") == "plain" and not r.get("extra")}
    mirror_cells = [r for r in mcu if r["code"] == PRE and not r.get("extra")]
    mirror_agree = sum(1 for r in mirror_cells if mirror.get((r["profile"], r["compiler"], r["level"])) == r.get("d1"))

    values = {
        "rq1_cells": len(cases),
        "rq1_invalid": sum(1 for r in cases if not r.get("valid")),
        "rq1_inconsistent": sum(1 for r in cases if not r.get("consistent")),
        "rq1_expectations": sum(1 for x in rows if x["status"] != "no expectation"),
        "rq1_reproduced": sum(1 for x in rows if x["status"] == "reproduced"),
        "rq1_x86_cells": len(x86),
        "rq1_d1_d3_agree": agree,
        "rq1_postfix_cells": len(post),
        "rq1_postfix_violations": sum(1 for r in post if r.get("d1") != "clean"),
        "rq1_postfix_d3_flagged": sum(1 for r in post if r.get("d3") == "flagged"),
        "rq1_mirror_cells": len(mirror_cells),
        "rq1_mirror_agree": mirror_agree,
    }
    for p in matrix["profiles"]:
        values[f"rq1_prefix_violations_{p}"] = sum(1 for r in mcu if r["profile"] == p and r["code"] == PRE
                                                   and r.get("d1") == "violation")
        values[f"rq1_prefix_cells_{p}"] = sum(1 for r in mcu if r["profile"] == p and r["code"] == PRE)
    for code in (PRE, POST):
        values[f"rq1_x86_violations_{code}"] = sum(1 for r in x86 if r["code"] == code and r.get("d1") == "violation")
    for x in rows:
        values[f"rq1_status_{x['id']}"] = x["status"]

    path = root / "docs" / "results" / "rq1.md"
    return {path: _markdown(rows, values, index, matrix, cases)}, values


def _verdict(r):
    if r is None:
        return "missing"
    word = r.get("d1", "error")
    if r.get("d3") is not None:
        word += ", D3 " + r["d3"]
    return word


def _markdown(rows, v, index, matrix, cases):
    out = ["# RQ1 results: the Clangover case", "",
           "Generated by `scripts/recompute.py` from `results/cases.jsonl`, `results/cells.jsonl` and "
           "`config/expected_cases.json`. Do not edit by hand.", "",
           f"Function `poly_frommsg` of the Kyber reference implementation (`KYBER_K=2`), before the fix "
           f"(`{PRE}`) and after it (`{POST}`). Cells: {v['rq1_cells']}. Invalid: {v['rq1_invalid']}. "
           f"Cells where D1 and D2 disagree: {v['rq1_inconsistent']}. On x86-64, D1 and D3 give the same "
           f"verdict in {v['rq1_d1_d3_agree']} of {v['rq1_x86_cells']} cells.", "",
           "## Expectations written before the detector ran", "",
           "| Id | Code | Target | Compilers | Flag sets | Expected | Source | Observed | Result |",
           "|---|---|---|---|---|---|---|---|---|"]
    for x in rows:
        e = x["expectation"]
        comps = ", ".join(COMPILER_LABEL[c] for c in e["compilers"])
        flags = ", ".join(_flags_text(f) for f in e["flags"])
        want = "none" if e["d1"] == "none" else f"D1 {e['d1']}"
        if "d3" in e:
            want += f", D3 {e['d3']}"
        if e.get("d2_conditional_branch_present"):
            want += ", D2 lists a conditional branch"
        code = "pre-fix" if e["code"] == PRE else "post-fix"
        out.append(f"| {x['id']} | {code} | {PROFILE_LABEL[e['profile']]} | {comps} | {flags} | {want} | "
                   f"{e['source']} | {x['observed']} | {x['status']} |")

    flag_sets = sorted({tuple([r["level"]] + list(r.get("extra") or [])) for r in cases if r["profile"] == "x86_64"},
                       key=lambda f: (len(f), f))
    for code, title in ((PRE, "before the fix"), (POST, "after the fix")):
        out += ["", f"## x86-64, every compiler and flag set, {title}", "",
                "| Flag set | " + " | ".join(COMPILER_LABEL[c] for c in matrix["compilers"]) + " |",
                "|---|" + "---|" * len(matrix["compilers"])]
        for f in flag_sets:
            out.append(f"| {_flags_text(f)} | " + " | ".join(
                _verdict(index.get(_key(code, "x86_64", c, f))) for c in matrix["compilers"]) + " |")

    out += ["", "## RV64IMAC, clang 18.1.3 (Ubuntu), with and without GlobalISel", "",
            "| Level | pre-fix | pre-fix, `-fglobal-isel` | post-fix | post-fix, `-fglobal-isel` |",
            "|---|---|---|---|---|"]
    for lv in matrix["levels"]:
        cols = [_verdict(index.get(_key(code, "rv64", "ubuntu-clang-18.1.3", [lv] + g)))
                for code in (PRE, POST) for g in ([], ["-fglobal-isel"])]
        out.append(f"| `{lv}` | " + " | ".join(cols) + " |")

    out += ["", "## Extension to the microcontroller profiles, before the fix", "",
            "Each entry gives the optimisation levels at which D1 reports a violation.", "",
            "| Profile | " + " | ".join(COMPILER_LABEL[c] for c in matrix["compilers"]) + " |",
            "|---|" + "---|" * len(matrix["compilers"])]
    for p in matrix["profiles"]:
        cols = []
        for c in matrix["compilers"]:
            bad = [lv for lv in matrix["levels"] if (index.get(_key(PRE, p, c, [lv])) or {}).get("d1") == "violation"]
            cols.append(" ".join(f"`{lv}`" for lv in bad) if bad else "none")
        out.append(f"| {PROFILE_LABEL[p]} | " + " | ".join(cols) + " |")
    out += ["", f"After the fix, D1 reports {v['rq1_postfix_violations']} violations in "
                f"{v['rq1_postfix_cells']} cells over all targets.", "",
            f"The Tier A function `{MIRROR}`, which mirrors the pre-fix loop, gives the same D1 verdict as the "
            f"real pre-fix code in {v['rq1_mirror_agree']} of {v['rq1_mirror_cells']} microcontroller cells."]
    return "\n".join(out) + "\n"


def stats(root):
    """Counts used by the gate checks."""
    _, values = outputs(root)
    return values


def by_status(root):
    cases = _load(root / "results" / "cases.jsonl")
    exp = json.loads((root / "config" / "expected_cases.json").read_text())
    groups = defaultdict(list)
    for x in evaluate(exp["expectations"], _index(cases)):
        groups[x["status"]].append(x["id"])
    return dict(groups)
