"""RQ1 tables and claims, recomputed from the raw cell logs with the standard library only.

Called by scripts/recompute.py. Like that script it reads only results/*.jsonl and
config/*.json, and it does not import the harness.
"""
import json
import os
from collections import Counter, defaultdict
from statistics import median

PROFILE_LABEL = {"m0plus": "Cortex-M0+", "m4": "Cortex-M4", "m33": "Cortex-M33", "rv32imc": "RV32IMC",
                 "x86_64": "x86-64", "rv64": "RV64IMAC"}
COMPILER_LABEL = {"llvm-15.0.6": "clang 15.0.6", "llvm-17.0.6": "clang 17.0.6",
                  "ubuntu-clang-18.1.3": "clang 18.1.3 (Ubuntu)", "llvm-23.1.7": "clang 23.1.7"}
PRE, POST = "kyber-b628ba7", "kyber-9b8d306"
LEVELS = ["-O1", "-O2", "-O3", "-Os", "-Oz"]
MIRROR = "ct_frommsg_bits"


def _and_list(items):
    """"a", "a and b", "a, b and c", or "none"."""
    items = list(items)
    if not items:
        return "none"
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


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
        counts = {}
        d1 = Counter(r.get("d1") for r in cells)
        parts = ["D1 " + ", ".join(f"{word} in {count} of {n}" for word, count in sorted(d1.items()))]
        ok = missing == 0 and n > 0 and all(r.get("valid") and r.get("consistent") for r in cells)
        if e["d1"] in ("violation", "clean"):
            ok = ok and d1.get(e["d1"], 0) == n
        if "d3" in e:
            d3 = Counter(r.get("d3") for r in cells)
            parts.append("D3 " + ", ".join(f"{word} in {count} of {n}" for word, count in sorted(d3.items())))
            ok = ok and d3.get(e["d3"], 0) == n
        if e.get("d2_conditional_branch_present") and cells:
            listed = [len(_cond_branches(r.get("d2_candidates", []))) for r in cells]
            unrun = [len(_cond_branches(r.get("d2_not_executed", []))) for r in cells]
            parts.append(f"D2 lists {min(listed)} to {max(listed)} conditional branches per cell, "
                         f"{min(unrun)} to {max(unrun)} of them never executed in the D1 runs")
            counts = {"listed_min": min(listed), "listed_max": max(listed), "unrun_min": min(unrun),
                      "unrun_max": max(unrun)}
            # the remark of S5: the branches are in the binary, but the path that runs does
            # not contain them, so at least one listed branch must stay unexecuted in every cell
            ok = ok and min(unrun) > 0
        if e["d1"] == "none":
            status = "no expectation"
        else:
            status = "reproduced" if ok else "differs"
        rows.append({"id": e["id"], "expectation": e, "cells": n, "missing": missing,
                     "violations": d1.get("violation", 0), "observed": ", ".join(parts), "status": status,
                     "d2_counts": counts})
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
    mcu = [r for r in cases if r["profile"] in matrix["profiles"]]

    values = case_values(cases, rows)
    values.update(x86_values(x86))
    values.update(mirror_values(cells, mcu))
    values.update(prefix_values(mcu, matrix["profiles"]))
    for code in (PRE, POST):
        values[f"rq1_x86_violations_{code}"] = sum(1 for r in x86 if r["code"] == code and r.get("d1") == "violation")
    for x in rows:
        values[f"rq1_status_{x['id']}"] = x["status"]
        values[f"rq1_cells_{x['id']}"] = x["cells"]
        values[f"rq1_violations_{x['id']}"] = x["violations"]
        # the conditional branches that D2 lists per cell, and those that no D1 run executes
        for name, count in x["d2_counts"].items():
            values[f"rq1_{name}_{x['id']}"] = count

    path = root / "docs" / "results" / "rq1.md"
    files = {path: _markdown(rows, values, index, matrix, cases)}
    values.update(primer_values(cells))
    values.update(it_values(cells))
    # facts over all three matrices, the D1 runs per cell among them
    prot = _load(root / "results" / "protections.jsonl")
    values.update(log_values(cells + cases + prot))
    values["cells_ct_minmax"] = function_cells("ct_minmax", cells, cases, prot)
    # pre-fix and post-fix RQ1 cells whose GlobalISel fallback reports name invntt of ntt.c,
    # and those that name the function under test of the case
    for name in ("invntt", "poly_frommsg"):
        values[f"rq1_fallback_cells_{name}"] = fallback_cells(cases, name)
    values.update(globalisel_values(cases))
    more_files, more_values = rq3_outputs(root, cells)
    files.update(more_files)
    values.update(more_values)
    return files, values


def case_values(cases, rows):
    """Counts over all RQ1 cells and the rows of the expectations: the cells, those that are
    invalid and those in which D1 and D2 disagree, the expectations with a source and those
    reproduced, and the post-fix cells, those for which D1 does not give clean and those
    that D3 flags."""
    post = [r for r in cases if r["code"] == POST]
    return {
        "rq1_cells": len(cases),
        "rq1_invalid": sum(1 for r in cases if not r.get("valid")),
        "rq1_inconsistent": sum(1 for r in cases if not r.get("consistent")),
        "rq1_expectations": sum(1 for x in rows if x["status"] != "no expectation"),
        "rq1_reproduced": sum(1 for x in rows if x["status"] == "reproduced"),
        "rq1_postfix_cells": len(post),
        "rq1_postfix_violations": sum(1 for r in post if r.get("d1") != "clean"),
        "rq1_postfix_d3_flagged": sum(1 for r in post if r.get("d3") == "flagged"),
    }


def prefix_values(mcu, profiles):
    """For each microcontroller profile: the pre-fix RQ1 cells, those with a D1 violation, and
    in words the levels and the compilers of these, so that the README can name them."""
    values = {}
    for p in profiles:
        bad = [r for r in mcu if r["profile"] == p and r["code"] == PRE and r.get("d1") == "violation"]
        values[f"rq1_prefix_violations_{p}"] = len(bad)
        values[f"rq1_prefix_cells_{p}"] = sum(1 for r in mcu if r["profile"] == p and r["code"] == PRE)
        levels = sorted({r["level"] for r in bad}, key=LEVELS.index)
        compilers = sorted({r["compiler"] for r in bad}, key=list(COMPILER_LABEL).index)
        values[f"rq1_prefix_levels_{p}"] = _and_list(levels)
        values[f"rq1_prefix_compilers_{p}"] = _and_list(COMPILER_LABEL[c] for c in compilers)
    return values


# D1 and D3 agree when D1 reports a violation and D3 flags, or both are clean.
AGREE = {("violation", "flagged"), ("clean", "clean")}


def x86_values(x86):
    """The facts of the x86-64 RQ1 cells: in how many D1 and D3 agree (AGREE), all D3 reports
    of a jump or a value that depends on the secret (not only the at most ten that a cell
    keeps in d3_reports, which are counted apart), those of a value, and the cells in which
    D3 flags, ends in an error or ends on a fatal signal."""
    return {
        "rq1_x86_cells": len(x86),
        "rq1_d1_d3_agree": sum(1 for r in x86 if (r.get("d1"), r.get("d3")) in AGREE),
        "rq1_d3_reports": sum((r.get("d3_report_counts") or {}).get(k, 0) for r in x86 for k in ("conditional", "value")),
        "rq1_d3_value_reports": sum((r.get("d3_report_counts") or {}).get("value", 0) for r in x86),
        "rq1_d3_errors": sum(1 for r in x86 if r.get("d3") == "error"),
        "rq1_d3_flagged_cells": sum(1 for r in x86 if r.get("d3") == "flagged"),
        "rq1_d3_fatal_cells": sum(1 for r in x86 if r.get("d3_fatal_signal")),
        "rq1_d3_kept_reports": sum(len(r.get("d3_reports") or []) for r in x86),
    }


def mirror_values(cells, mcu):
    """The pre-fix RQ1 cells on the microcontroller profiles (`mcu`) without extra flags, and
    those whose D1 verdict is that of the plain RQ2 cell of MIRROR, the Tier A function that
    mirrors the pre-fix loop, with the same profile, compiler and level."""
    mirror = {(r["profile"], r["compiler"], r["level"]): r.get("d1") for r in cells
              if r.get("function") == MIRROR and r.get("variant") == "plain" and not r.get("extra")}
    pre = [r for r in mcu if r["code"] == PRE and not r.get("extra")]
    return {"rq1_mirror_cells": len(pre),
            "rq1_mirror_agree": sum(1 for r in pre if mirror.get((r["profile"], r["compiler"], r["level"])) == r.get("d1"))}


def function_cells(name, *logs):
    """The cells of the function `name` in all the logs given."""
    return sum(1 for log in logs for r in log if r.get("function") == name)


def globalisel_values(cases):
    """The RQ1 cells built with -fglobal-isel, and those whose GlobalISel fallback reports
    name any function."""
    gisel = [r for r in cases if "-fglobal-isel" in (r.get("extra") or [])]
    return {"rq1_globalisel_cells": len(gisel),
            "rq1_fallback_cells": sum(1 for r in gisel if r.get("globalisel_fallback_functions"))}


def fallback_cells(cases, name):
    """The RQ1 cells whose GlobalISel fallback reports name the Kyber function `name`, which
    the reports give with the prefix pqcrystals_kyber512_ref_."""
    return sum(1 for r in cases if any(f.removeprefix("pqcrystals_kyber512_ref_") == name
                                       for f in r.get("globalisel_fallback_functions") or []))


# the -mllvm option that clang 15.0.6 adds to every compiler invocation by itself
BENIGN_MLLVM = "-treat-scalable-fixed-error-as-warning"


def log_values(records):
    """Facts that hold over the cells of all three logs: their number, the fewest and the
    most D1 runs of a cell, the harness versions that logged them, and the cells with an instruction set
    problem, those with a wrong output in D1 or in D3, those whose recorded wrong outputs
    (of the first five failing runs) name a changed input buffer, those in which D2 left a
    code byte undecoded, the function under test or a function that it reaches fell back
    from GlobalISel, D2 lists a blx, or the flags hold -mcmse (the Armv8-M Security
    Extension), and the cells whose compiler invocation holds BENIGN_MLLVM after -mllvm, all
    of them and those of a compiler other than clang 15.0.6."""
    def mnemonics(r):
        return [c.split()[1] for c in r.get("d2_candidates") or [] if len(c.split()) > 1]

    def mllvm(r):
        cc1 = r.get("cc1_codegen") or []
        return [cc1[i + 1] for i, a in enumerate(cc1) if a == "-mllvm" and i + 1 < len(cc1)]
    runs = [r["d1_runs"] for r in records if r.get("d1_runs")]
    benign = [r for r in records if BENIGN_MLLVM in mllvm(r)]
    return {
        "logs_cells": len(records),
        "runs_min": min(runs) if runs else "n/a",
        "runs_max": max(runs) if runs else "n/a",
        "logs_harness": ", ".join(sorted({str(r.get("harness")) for r in records})),
        "logs_isa_problem_cells": sum(1 for r in records if r.get("isa_problems")),
        "logs_wrong_output_cells": sum(1 for r in records if r.get("output_mismatches") or r.get("d3_output_mismatches")),
        "logs_input_changed_cells": sum(1 for r in records if any("input buffer" in m for m in r.get("output_mismatches") or [])),
        "logs_undecoded_cells": sum(1 for r in records if any("D2 decoded" in p for p in r.get("isa_problems") or [])),
        "logs_fallback_reached_cells": sum(1 for r in records if r.get("globalisel_fallback")),
        "logs_blx_cells": sum(1 for r in records if any(m.startswith("blx") for m in mnemonics(r))),
        "logs_cmse_cells": sum(1 for r in records if "-mcmse" in (r.get("flags") or [])),
        "logs_benign_option_cells": len(benign),
        "logs_benign_option_other_cells": sum(1 for r in benign if r.get("compiler") != "llvm-15.0.6"),
    }


def it_values(cells):
    """In how many cells that branch on the Cortex-M0+ does the cell of the same function,
    compiler and level on the Cortex-M4 and on the Cortex-M33 contain conditionally executed
    (IT block) instructions."""
    idx = {(r["function"], r["profile"], r["compiler"], r["level"]): r for r in cells
           if r.get("variant") == "plain" and not r.get("extra")}
    values = {}
    for p in ("m4", "m33"):
        values[f"rq2_it_where_m0plus_branches_{p}"] = sum(
            1 for (f, pp, c, lv), r in idx.items() if pp == "m0plus" and r.get("d1") == "violation"
            and (idx.get((f, p, c, lv)) or {}).get("d2_predicated", 0) > 0)
    return values


def primer_values(cells):
    """The numbers that docs/primer.md quotes for its worked example."""
    values = {}
    for r in cells:
        if (r.get("function"), r.get("compiler"), r.get("level"), r.get("variant")) == \
                ("ct_sel_and_or", "llvm-23.1.7", "-O2", "plain") and not r.get("extra"):
            p = r["profile"]
            values[f"primer_d1_{p}"] = r["d1"]
            div = r.get("d1_divergence") or {}
            if div:
                values[f"primer_branch_{p}"] = f"{div['branch_addr']:#x}"
                values[f"primer_next_{p}"] = " and ".join(f"{a:#x}" for a in div["next_addrs"])
            values[f"primer_insns_{p}"] = (f"{r['insns_min']}" if r["insns_min"] == r["insns_max"]
                                           else f"{r['insns_min']} or {r['insns_max']}")
    return values


VARIANT_LABEL = {"plain": "plain", "asm_barrier": "empty asm barrier", "asm_volatile_barrier": "empty asm volatile barrier",
                 "volatile_barrier": "volatile barrier", "flags_gm": "S3 flags", "flags_gm_ctgrep": "S3 and S4 flags"}
BARRIERS = ("asm_barrier", "asm_volatile_barrier", "volatile_barrier")


def _pct(new, old):
    return 100.0 * (new - old) / old


def _fmt_pct(x):
    return f"{x:+.1f}%"


def rq3_outputs(root, cells):
    """RQ3: violations and costs of the protection variants against the plain RQ2 cells."""
    prot = _load(root / "results" / "protections.jsonl")
    m = json.loads((root / "config" / "matrix.json").read_text())["rq3"]
    variants = ["plain"] + m["variants"]

    def k(r):
        return (r["function"], r["profile"], r["compiler"], r["level"])

    plain = {k(r): r for r in cells if r.get("function") in m["functions"] and r.get("variant") == "plain"
             and not r.get("extra")}
    var = {(r["variant"],) + k(r): r for r in prot if not r.get("extra")}
    keys = [(f, p, c, lv) for f in m["functions"] for p in m["profiles"] for c in m["compilers"] for lv in m["levels"]]

    def get(v, key):
        return plain.get(key) if v == "plain" else var.get((v,) + key)

    viol = Counter()
    present = 0
    for v in variants:
        for key in keys:
            r = get(v, key)
            if r is not None:
                present += v != "plain"
                if r.get("d1") == "violation":
                    viol[(v, key[0], key[1])] += 1
    if os.environ.get("CTMCU_PLANT") == "P16":   # planted fault: miscount by one
        viol[("plain", m["functions"][0], m["profiles"][0])] += 1

    values = {"rq3_cells": len(prot), "rq3_expected_cells": len(keys) * len(m["variants"]),
              "rq3_present": present,
              "rq3_invalid": sum(1 for r in prot if not r.get("valid")),
              "rq3_inconsistent": sum(1 for r in prot if not r.get("consistent")),
              "rq3_functions": len(m["functions"]), "rq3_variants": len(m["variants"]),
              "rq3_cells_per_function": len(m["profiles"]) * len(m["compilers"]) * len(m["levels"]),
              "rq3_cells_per_profile": len(m["functions"]) * len(m["compilers"]) * len(m["levels"]),
              "rq3_cells_per_variant": len(keys)}
    for v in variants:
        values[f"rq3_violations_{v}"] = sum(n for (vv, f, p), n in viol.items() if vv == v)
        for p in m["profiles"]:
            values[f"rq3_violations_{v}_{p}"] = sum(n for (vv, f, pp), n in viol.items() if vv == v and pp == p)
    for v in m["variants"]:
        removed = kept = introduced = same_verdict = same_object = 0
        for key in keys:
            a, b = plain.get(key), var.get((v,) + key)
            if a is None or b is None:
                continue
            pa, pb = a.get("d1") == "violation", b.get("d1") == "violation"
            removed += pa and not pb
            kept += pa and pb
            introduced += pb and not pa
            same_verdict += a.get("d1") == b.get("d1")
            same_object += a.get("object_sha256") == b.get("object_sha256")
        values.update({f"rq3_removed_{v}": removed, f"rq3_kept_{v}": kept, f"rq3_introduced_{v}": introduced,
                       f"rq3_same_verdict_{v}": same_verdict, f"rq3_same_object_{v}": same_object})
        for f in m["functions"]:
            values[f"rq3_same_object_{v}_{f}"] = sum(
                1 for key in keys if key[0] == f and plain.get(key) and var.get((v,) + key)
                and plain[key].get("object_sha256") == var[(v,) + key].get("object_sha256"))
        changed = [key for key in keys if plain.get(key) and var.get((v,) + key)
                   and plain[key].get("object_sha256") != var[(v,) + key].get("object_sha256")]
        values[f"rq3_changed_functions_{v}"] = ", ".join(sorted({k[0] for k in changed})) or "none"
        values[f"rq3_changed_levels_{v}"] = ", ".join(sorted({k[3] for k in changed})) or "none"
        for p in m["profiles"]:
            size, insns = [], []
            for key in keys:
                if key[1] != p:
                    continue
                a, b = plain.get(key), var.get((v,) + key)
                if a is None or b is None:
                    continue
                size.append((_pct(b["code_size_object"], a["code_size_object"]), key[0]))
                insns.append((_pct(b["insns_max"], a["insns_max"]), key[0]))
            values[f"rq3_size_median_{v}_{p}"] = _fmt_pct(median(x for x, _ in size)) if size else "n/a"
            values[f"rq3_size_max_{v}_{p}"] = _fmt_pct(max(size)[0]) if size else "n/a"
            values[f"rq3_size_max_function_{v}_{p}"] = max(size)[1] if size else "n/a"
            values[f"rq3_insns_median_{v}_{p}"] = _fmt_pct(median(x for x, _ in insns)) if insns else "n/a"
            values[f"rq3_insns_max_{v}_{p}"] = _fmt_pct(max(insns)[0]) if insns else "n/a"
            values[f"rq3_insns_max_function_{v}_{p}"] = max(insns)[1] if insns else "n/a"
    values["rq3_violations_m4_m33"] = sum(viol[(v, f, p)] for v in ["plain"] + list(m["variants"])
                                          for f in m["functions"] for p in ("m4", "m33") if p in m["profiles"])
    for v in m["variants"]:
        values[f"rq3_helper_cells_{v}"] = sum(1 for r in prot if r.get("variant") == v and r.get("d2_reachable"))
        values[f"rq3_helper_functions_{v}"] = ", ".join(sorted({f for r in prot if r.get("variant") == v
                                                                for f in r.get("d2_reachable") or []})) or "none"
    # over the three barriers: the functions and profiles of the cells that reach a helper
    # through calls, and the helpers that they reach
    reaching = [r for r in prot if r.get("variant") in BARRIERS and r.get("d2_reachable")]
    values["rq3_helper_callers_barriers"] = ", ".join(sorted({r["function"] for r in reaching})) or "none"
    values["rq3_helper_profiles_barriers"] = ", ".join(
        PROFILE_LABEL.get(p, p) for p in sorted({r["profile"] for r in reaching})) or "none"
    values["rq3_helper_functions_barriers"] = ", ".join(sorted({f for r in reaching for f in r["d2_reachable"]})) or "none"
    # the share of the violations of the plain form that the barriers remove, in whole percent
    shares = sorted({round(100 * values[f"rq3_removed_{v}"] / values["rq3_violations_plain"])
                     for v in BARRIERS if v in m["variants"]}) if values.get("rq3_violations_plain") else []
    values["rq3_barrier_removed_pct"] = (f"{shares[0]}%" if len(shares) == 1
                                         else f"{shares[0]}% to {shares[-1]}%" if shares else "none")
    for va, vb in (("flags_gm", "flags_gm_ctgrep"), ("asm_barrier", "asm_volatile_barrier")):
        pairs = [(var.get((va,) + key), var.get((vb,) + key)) for key in keys]
        pairs = [(a, b) for a, b in pairs if a and b]
        values[f"rq3_same_object_{va}_{vb}"] = sum(1 for a, b in pairs if a.get("object_sha256") == b.get("object_sha256"))
        values[f"rq3_differ_object_{va}_{vb}"] = len(pairs) - values[f"rq3_same_object_{va}_{vb}"]
        values[f"rq3_same_verdict_{va}_{vb}"] = sum(1 for a, b in pairs if a.get("d1") == b.get("d1"))
        values[f"rq3_pairs_{va}_{vb}"] = len(pairs)
    per_fn = {}
    for f in m["functions"]:
        base = sum(viol[("plain", f, p)] for p in m["profiles"])
        left = max(sum(viol[(v, f, p)] for p in m["profiles"]) for v in BARRIERS if v in m["variants"])
        per_fn[f] = "all removed" if left == 0 else ("none removed" if left == base else "some removed")
    for word in ("all removed", "some removed", "none removed"):
        values["rq3_barrier_functions_" + word.split()[0]] = sum(1 for x in per_fn.values() if x == word)
    # cells in which every barrier was run and all of them give the same D1 verdict
    barriers = [v for v in BARRIERS if v in m["variants"]]
    values["rq3_barrier_same_verdict"] = sum(
        1 for key in keys if all(var.get((v,) + key) for v in barriers)
        and len({var[(v,) + key].get("d1") for v in barriers}) == 1)

    path = root / "docs" / "results" / "rq3.md"
    return {path: _rq3_markdown(m, variants, viol, values, per_fn)}, values


def _rq3_markdown(m, variants, viol, v, per_fn):
    n_prof = len(m["functions"]) * len(m["compilers"]) * len(m["levels"])
    out = ["# RQ3 results: protections and their cost", "",
           "Generated by `scripts/recompute.py` from `results/cells.jsonl` (plain form) and "
           "`results/protections.jsonl` (variants). Do not edit by hand.", "",
           f"Functions: the {v['rq3_functions']} Tier A functions with at least one violation in RQ2. Variant cells: "
           f"{v['rq3_cells']}. Invalid: {v['rq3_invalid']}. Cells where D1 and D2 disagree: {v['rq3_inconsistent']}.", "",
           "Variants: empty asm barrier (`CTM_VARIANT_ASM`), the same written as `asm volatile` "
           "(`CTM_VARIANT_ASM_VOLATILE`), volatile barrier (`CTM_VARIANT_VOLATILE`), S3 flags "
           "(`-mllvm --disable-cgp-select2branch=true -mllvm --unswitch-threshold=1 -fno-vectorize`, the x86 cmov "
           "option is left out on these targets) and S3 and S4 flags (adds `-mllvm --disable-select-optimize=true "
           "-mllvm --fast-isel=false`). The barrier sits where each function's source puts `CTM_BARRIER32` or "
           "`CTM_BARRIER64`.", "",
           f"## Violating cells per variant and profile (of {n_prof} per profile)", "",
           "| Variant | " + " | ".join(PROFILE_LABEL[p] for p in m["profiles"]) + " |",
           "|---|" + "---|" * len(m["profiles"])]
    for var in variants:
        out.append(f"| {VARIANT_LABEL[var]} | " + " | ".join(
            str(v[f"rq3_violations_{var}_{p}"]) for p in m["profiles"]) + " |")
    out += ["", "## Change against the plain form, over all profiles", "",
            "| Variant | Violations removed | Violations kept | Violations introduced | Same verdict as plain | "
            "Same object code as plain |", "|---|---|---|---|---|---|"]
    total = len(m["functions"]) * len(m["profiles"]) * len(m["compilers"]) * len(m["levels"])
    for var in m["variants"]:
        out.append(f"| {VARIANT_LABEL[var]} | {v[f'rq3_removed_{var}']} | {v[f'rq3_kept_{var}']} | "
                   f"{v[f'rq3_introduced_{var}']} | {v[f'rq3_same_verdict_{var}']} of {total} | "
                   f"{v[f'rq3_same_object_{var}']} of {total} |")
    out += ["", "## Violating cells per function (of "
            f"{len(m['compilers']) * len(m['levels'])} per profile)", "",
            "Columns: " + ", ".join(VARIANT_LABEL[v] for v in variants) + ".", "",
            "| Function | " + " | ".join(PROFILE_LABEL[p] for p in m["profiles"]) + " | Barriers |",
            "|---|" + "---|" * len(m["profiles"]) + "---|"]
    for f in m["functions"]:
        cols = [" ".join(str(viol[(var, f, p)]) for var in variants) for p in m["profiles"]]
        out.append(f"| `{f}` | " + " | ".join(cols) + f" | {per_fn[f]} |")
    out += ["", "## Cost against the plain form", "",
            "Median and largest change per profile over all cells, for the code size of the function in the object "
            "file and for the largest number of executed instructions over the D1 runs.", "",
            "| Variant | Measure | " + " | ".join(PROFILE_LABEL[p] for p in m["profiles"]) + " |",
            "|---|---|" + "---|" * len(m["profiles"])]
    for var in m["variants"]:
        for meas, key in (("code size", "size"), ("executed instructions", "insns")):
            out.append(f"| {VARIANT_LABEL[var]} | {meas} | " + " | ".join(
                f"{v[f'rq3_{key}_median_{var}_{p}']} (max {v[f'rq3_{key}_max_{var}_{p}']})" for p in m["profiles"]) + " |")
    out += ["", "Function with the largest change, per variant, measure and profile:", "",
            "| Variant | Measure | " + " | ".join(PROFILE_LABEL[p] for p in m["profiles"]) + " |",
            "|---|---|" + "---|" * len(m["profiles"])]
    for var in m["variants"]:
        for meas, key in (("code size", "size"), ("executed instructions", "insns")):
            out.append(f"| {VARIANT_LABEL[var]} | {meas} | " + " | ".join(
                f"`{v[f'rq3_{key}_max_function_{var}_{p}']}`" for p in m["profiles"]) + " |")
    helpers = [var for var in m["variants"] if v[f"rq3_helper_cells_{var}"]]
    if helpers:
        out += ["", "Cells whose function calls another function: " + ", ".join(
            f"{v[f'rq3_helper_cells_{var}']} {VARIANT_LABEL[var]} cells call {v[f'rq3_helper_functions_{var}']}"
            for var in helpers) + ". The helpers come from `runtime/rt.c`. The executed instructions of such a cell "
            "include those of the helper, its code size counts only the function itself."]
    return "\n".join(out) + "\n"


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
           f"verdict in {v['rq1_d1_d3_agree']} of {v['rq1_x86_cells']} cells. D3 gives "
           f"{v['rq1_d3_reports']} reports of a jump or a value that depends on the secret (Valgrind shows a "
           f"repeated error once and compares only the top four frames of the call stack, S11 sections 2.4 and "
           f"2.7.3), "
           f"{v['rq1_d3_value_reports']} of them of a value used as an address or a jump target, and ends in an "
           f"error (a Memcheck error of another kind, a fatal signal or an exit status that does not match the "
           f"errors) in {v['rq1_d3_errors']} cells.", "",
           "## Expected results and observed verdicts", "",
           "E1 to E8 were committed before the detectors were committed, E9 and E10 before their cells were added. E8 and E10 to E13 "
           "carry no expectation. E11 to E13 were added after a review round had reported their result. The evaluation of E2 "
           "was made stricter in round 7: it requires a listed conditional branch that no D1 run executes (R7-1 in "
           "docs/review.md).", "",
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
            want += ", D2 lists a conditional branch that no D1 run executes"
        code = "pre-fix" if e["code"] == PRE else "post-fix"
        out.append(f"| {x['id']} | {code} | {PROFILE_LABEL[e['profile']]} | {comps} | {flags} | {want} | "
                   f"{e['source']} | {x['observed']} | {x['status']} |")

    for code, title in ((PRE, "before the fix"), (POST, "after the fix")):
        flag_sets = sorted({tuple([r["level"]] + list(r.get("extra") or [])) for r in cases
                            if r["profile"] == "x86_64" and r["code"] == code}, key=lambda f: (len(f), f))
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

    for code, title in ((PRE, "before the fix"), (POST, "after the fix")):
        out += ["", f"## Extension to the microcontroller profiles, {title}", "",
                "Each entry gives the optimisation levels at which D1 reports a violation.", "",
                "| Profile | " + " | ".join(COMPILER_LABEL[c] for c in matrix["compilers"]) + " |",
                "|---|" + "---|" * len(matrix["compilers"])]
        for p in matrix["profiles"]:
            cols = []
            for c in matrix["compilers"]:
                bad = [lv for lv in matrix["levels"] if (index.get(_key(code, p, c, [lv])) or {}).get("d1") == "violation"]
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
