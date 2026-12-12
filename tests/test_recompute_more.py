"""The recompute scripts must be able to fail: a wrong, missing or invalid cell gives
"differs" in the RQ1 comparison, and each key counts what it names, also where the logs
give all cells or none."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("recompute_more", ROOT / "scripts" / "recompute_more.py")
rm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rm)

EXP = {"id": "T1", "code": rm.PRE, "profile": "x86_64", "compilers": ["c1", "c2"], "flags": [["-O1"], ["-O2", "-x"]],
       "d1": "violation", "d3": "flagged", "source": "test"}


def cell(comp, flags, d1="violation", d3="flagged", valid=True, consistent=True, cands=None, unrun=None):
    return {"code": rm.PRE, "profile": "x86_64", "compiler": comp, "level": flags[0], "extra": flags[1:],
            "d1": d1, "d3": d3, "valid": valid, "consistent": consistent,
            "d2_candidates": cands if cands is not None else ["0x10 je 0x20 [cond_branch]"],
            "d2_not_executed": unrun or []}


def full(**kw):
    return [cell(c, f, **kw) for c in EXP["compilers"] for f in EXP["flags"]]


def status(records, exp=EXP):
    return rm.evaluate([exp], rm._index(records))[0]["status"]


def test_all_cells_match():
    assert status(full()) == "reproduced"


def test_one_clean_cell_differs():
    recs = full()
    recs[3]["d1"] = "clean"
    assert status(recs) == "differs"


def test_d3_disagreement_differs():
    recs = full()
    recs[0]["d3"] = "clean"
    assert status(recs) == "differs"


def test_missing_cell_differs():
    assert status(full()[1:]) == "differs"


def test_invalid_or_inconsistent_cell_differs():
    assert status(full(valid=False)) == "differs"
    assert status(full(consistent=False)) == "differs"


def test_branch_presence():
    exp = dict(EXP, d1="clean", d2_conditional_branch_present=True)
    exp.pop("d3")
    unrun = ["0x10 je 0x20 [cond_branch]"]
    assert status(full(d1="clean", unrun=unrun), exp) == "reproduced"
    assert status(full(d1="clean", cands=["0x10 call 0x40 [call]"]), exp) == "differs"
    # every listed branch runs, like the pointer tests at the entry: not the case of S5
    assert status(full(d1="clean"), exp) == "differs"
    # one cell without an unexecuted branch is enough to differ
    mixed = full(d1="clean", unrun=unrun)
    mixed[2]["d2_not_executed"] = []
    assert status(mixed, exp) == "differs"
    # an unexecuted call is not an unexecuted conditional branch
    calls = ["0x10 je 0x20 [cond_branch]", "0x30 call 0x40 [call]"]
    assert status(full(d1="clean", cands=calls, unrun=["0x30 call 0x40 [call]"]), exp) == "differs"


def test_branch_counts_per_cell():
    # the counts that the E2 row and the record of the reviews give per cell
    exp = dict(EXP, d1="clean", d2_conditional_branch_present=True)
    exp.pop("d3")
    # the smallest and the largest counts sit in the middle cells, and calls do not count
    branches = [f"0x{a:x} je 0x40 [cond_branch]" for a in range(0x10, 0x24, 4)]
    cells = full(d1="clean")
    for c, listed, unrun in zip(cells, (4, 3, 5, 4), (2, 1, 3, 2)):
        c["d2_candidates"] = branches[:listed] + ["0x30 call 0x40 [call]"]
        c["d2_not_executed"] = branches[:unrun] + ["0x30 call 0x40 [call]"]
    row = rm.evaluate([exp], rm._index(cells))[0]
    assert row["d2_counts"] == {"listed_min": 3, "listed_max": 5, "unrun_min": 1, "unrun_max": 3}
    assert rm.evaluate([dict(EXP)], rm._index(full()))[0]["d2_counts"] == {}


def test_no_expectation():
    exp = dict(EXP, d1="none")
    exp.pop("d3")
    assert status(full(), exp) == "no expectation"


def rq3_setup(tmp_path, plain_d1, variant_d1, size=(10, 12), insns=(20, 25)):
    import json
    m = {"rq2": {}, "rq3": {"functions": ["f"], "compilers": ["c"], "profiles": ["m0plus"], "levels": ["-O1", "-O2"],
                            "variants": ["asm_barrier"]}}
    (tmp_path / "config").mkdir()
    (tmp_path / "results").mkdir()
    (tmp_path / "config" / "matrix.json").write_text(json.dumps(m))
    cells, prot = [], []
    for lv, a, b in zip(["-O1", "-O2"], plain_d1, variant_d1):
        base = {"function": "f", "profile": "m0plus", "compiler": "c", "level": lv, "extra": [], "valid": True,
                "consistent": True}
        cells.append(dict(base, variant="plain", d1=a, object_sha256="x", code_size_object=size[0], insns_max=insns[0]))
        prot.append(dict(base, variant="asm_barrier", d1=b, object_sha256="y", code_size_object=size[1],
                         insns_max=insns[1]))
    (tmp_path / "results" / "protections.jsonl").write_text("\n".join(json.dumps(r) for r in prot) + "\n")
    return cells


def test_rq3_counts(tmp_path):
    cells = rq3_setup(tmp_path, ["violation", "clean"], ["clean", "violation"])
    _, v = rm.rq3_outputs(tmp_path, cells)
    assert (v["rq3_removed_asm_barrier"], v["rq3_kept_asm_barrier"], v["rq3_introduced_asm_barrier"]) == (1, 0, 1)
    assert v["rq3_violations_plain_m0plus"] == 1 and v["rq3_violations_asm_barrier_m0plus"] == 1
    assert v["rq3_size_median_asm_barrier_m0plus"] == "+20.0%"
    assert v["rq3_insns_median_asm_barrier_m0plus"] == "+25.0%"


def test_rq3_barrier_summary(tmp_path):
    cells = rq3_setup(tmp_path, ["violation", "violation"], ["violation", "clean"])
    _, v = rm.rq3_outputs(tmp_path, cells)
    assert v["rq3_barrier_functions_some"] == 1 and v["rq3_barrier_functions_all"] == 0


def _rq3_barrier_outputs(tmp_path, keeps):
    # one function on one profile with one compiler, at the levels of `keeps`, which maps a
    # level to the barriers that keep the violation of the plain form there (None: the last
    # barrier was not run)
    import json
    m = {"rq2": {}, "rq3": {"functions": ["f"], "compilers": ["c"], "profiles": ["m0plus"],
                            "levels": list(keeps), "variants": list(rm.BARRIERS)}}
    (tmp_path / "config").mkdir(exist_ok=True)
    (tmp_path / "results").mkdir(exist_ok=True)
    (tmp_path / "config" / "matrix.json").write_text(json.dumps(m))
    cells, prot = [], []
    for lv, kept in keeps.items():
        base = {"function": "f", "profile": "m0plus", "compiler": "c", "level": lv, "extra": [], "valid": True,
                "consistent": True, "object_sha256": "x", "code_size_object": 10, "insns_max": 20}
        cells.append(dict(base, variant="plain", d1="violation"))
        for v in rm.BARRIERS[:-1] if kept is None else rm.BARRIERS:
            prot.append(dict(base, variant=v, d1="violation" if v in (kept or ()) else "clean"))
    (tmp_path / "results" / "protections.jsonl").write_text("\n".join(json.dumps(r) for r in prot) + "\n")
    return rm.rq3_outputs(tmp_path, cells)[1]


def test_rq3_barriers_with_the_same_verdict(tmp_path):
    # a cell counts when every barrier gives the same D1 verdict, and not when one differs:
    # each barrier differs alone in one cell, so that no barrier or pair of barriers alone
    # gives the count, and in the last cell one barrier was not run
    b0, b1, b2 = rm.BARRIERS
    v = _rq3_barrier_outputs(tmp_path, {"-O1": (), "-O2": (b0,), "-O3": (b1,), "-Os": (b2,), "-Oz": None})
    assert v["rq3_barrier_same_verdict"] == 1 and v["rq3_cells_per_variant"] == 5


def test_rq3_share_that_the_barriers_remove(tmp_path):
    b0, b1, b2 = rm.BARRIERS
    # of 4 violations of the plain form, the barriers remove 3, 2 and 1, and then 2, 1 and 3,
    # so that no barrier or pair of barriers alone gives both ranges
    v = _rq3_barrier_outputs(tmp_path, {"-O1": (), "-O2": (b1, b2), "-O3": (b2,), "-Os": (b0, b1, b2)})
    assert [v[f"rq3_removed_{b}"] for b in rm.BARRIERS] == [3, 2, 1] and v["rq3_barrier_removed_pct"] == "25% to 75%"
    v = _rq3_barrier_outputs(tmp_path, {"-O1": (), "-O2": (b1,), "-O3": (b0, b1), "-Os": (b0, b1, b2)})
    assert [v[f"rq3_removed_{b}"] for b in rm.BARRIERS] == [2, 1, 3] and v["rq3_barrier_removed_pct"] == "25% to 75%"
    v = _rq3_barrier_outputs(tmp_path, {"-O1": (), "-O2": (b0, b1, b2), "-O3": (), "-Os": (b0, b1, b2)})
    assert v["rq3_barrier_removed_pct"] == "50%"


def test_facts_over_all_logs():
    plain = {"harness": "0.8.0", "isa_problems": [], "globalisel_fallback": False, "flags": ["-O2", "-mcpu=cortex-m33"],
             "d2_candidates": ["0x10 bl 0x40 [call]", "0x14 bx r3 [indirect]"], "d1_runs": 30}
    assert rm.log_values([plain]) == {"runs_min": 30, "runs_max": 30, "logs_harness": "0.8.0",
                                      "logs_isa_problem_cells": 0, "logs_wrong_output_cells": 0,
                                      "logs_input_changed_cells": 0, "logs_undecoded_cells": 0,
                                      "logs_fallback_reached_cells": 0, "logs_blx_cells": 0, "logs_cmse_cells": 0}
    # each fact holds in a number of cells of its own, so that a key that reads the field of
    # another fact gives another count
    records = [plain, dict(plain, harness="0.7.0", isa_problems=["g: D2 decoded 4 of 8 code bytes"], d1_runs=27)]
    records += [dict(plain, isa_problems=[p]) for p in ("mul is not in RV32IMC", "cbz is not in ARMv6-M", "fence")]
    records += [dict(plain, output_mismatches=[f"run {i}: input buffer a changed"]) for i in (1, 2)]
    records += [dict(plain, output_mismatches=["run 1: buffer out differs"])]
    records += [dict(plain, d3_output_mismatches=n) for n in (1, 2, 3, 0)]
    records += [dict(plain, d2_candidates=["0x10 blxne sb [cond_branch]"])] * 3
    records += [dict(plain, globalisel_fallback=True, d1_runs=54)] + [dict(plain, globalisel_fallback=True)] * 4
    records += [dict(plain, flags=["-O2", "-mcmse"])] * 7
    assert rm.log_values(records) == {"runs_min": 27, "runs_max": 54, "logs_harness": "0.7.0, 0.8.0",
                                      "logs_isa_problem_cells": 4, "logs_wrong_output_cells": 6,
                                      "logs_input_changed_cells": 2, "logs_undecoded_cells": 1,
                                      "logs_fallback_reached_cells": 5, "logs_blx_cells": 3, "logs_cmse_cells": 7}


def test_fallback_cells_name_the_function():
    cases = [{"globalisel_fallback_functions": ["pqcrystals_kyber512_ref_invntt"]},
             {"globalisel_fallback_functions": ["pqcrystals_kyber512_ref_poly_frommsg", "pqcrystals_kyber512_ref_cbd2"]},
             {"globalisel_fallback_functions": []}, {}]
    assert [rm.fallback_cells(cases, n) for n in ("invntt", "poly_frommsg", "cbd2", "ntt")] == [1, 1, 1, 0]


def test_rq3_helpers_of_the_barriers(tmp_path):
    # the functions, profiles and helpers of the barrier cells that reach a helper, not of
    # the flag variants
    import json
    m = {"rq2": {}, "rq3": {"functions": ["f", "g"], "compilers": ["c"], "profiles": ["m0plus", "m4"],
                            "levels": ["-O1"], "variants": list(rm.BARRIERS) + ["flags_gm"]}}
    (tmp_path / "config").mkdir()
    (tmp_path / "results").mkdir()
    (tmp_path / "config" / "matrix.json").write_text(json.dumps(m))
    cells, prot = [], []
    for f in ("f", "g"):
        for p in ("m0plus", "m4"):
            base = {"function": f, "profile": p, "compiler": "c", "level": "-O1", "extra": [], "valid": True,
                    "consistent": True, "object_sha256": "x", "code_size_object": 10, "insns_max": 20, "d1": "clean"}
            cells.append(dict(base, variant="plain"))
            for v in m["rq3"]["variants"]:
                # f on the Cortex-M0+ reaches a helper in every barrier, and each barrier has
                # one more cell with a helper that the other two lack, so that no barrier or
                # pair of barriers alone gives the keys. The flag variant must not count.
                reach = {("f", "m0plus"): {b: ["__aeabi_lmul"] for b in rm.BARRIERS},
                         ("g", "m0plus"): {rm.BARRIERS[0]: ["__aeabi_idiv"], "flags_gm": ["__aeabi_ldivmod"]},
                         ("g", "m4"): {rm.BARRIERS[1]: ["__aeabi_uidiv"]},
                         ("f", "m4"): {rm.BARRIERS[2]: ["__aeabi_uldivmod"]}}[(f, p)].get(v, [])
                prot.append(dict(base, variant=v, d2_reachable=reach))
    (tmp_path / "results" / "protections.jsonl").write_text("\n".join(json.dumps(r) for r in prot) + "\n")
    _, v = rm.rq3_outputs(tmp_path, cells)
    assert (v["rq3_helper_callers_barriers"], v["rq3_helper_profiles_barriers"], v["rq3_helper_functions_barriers"]) \
        == ("f, g", "Cortex-M0+, Cortex-M4", "__aeabi_idiv, __aeabi_lmul, __aeabi_uidiv, __aeabi_uldivmod")
    assert [v[f"rq3_helper_cells_{x}"] for x in m["rq3"]["variants"]] == [2, 2, 2, 1]


def test_log_facts_cover_all_three_logs(monkeypatch):
    # the facts over all logs are computed from every cell of the three logs of the repository
    seen = []
    log_values = rm.log_values
    monkeypatch.setattr(rm, "log_values", lambda records: seen.extend(records) or log_values(records))
    rm.outputs(ROOT)
    logs = [rm._load(ROOT / "results" / name) for name in ("cells.jsonl", "cases.jsonl", "protections.jsonl")]
    assert all(logs) and sorted(r["cell_id"] for r in seen) == sorted(r["cell_id"] for log in logs for r in log)


def test_facts_of_the_x86_cells():
    # D1 and D3 agree where D1 reports a violation and D3 flags, or both are clean, and not
    # where D3 ends in an error. Every report of the conditional and the value kind counts,
    # not one of another kind nor only the reports that a cell keeps, and a D3 error counts
    # apart from a fatal signal.
    def x(d1, d3, counts=None, kept=0, **kw):
        r = dict({"d1": d1, "d3": d3, "d3_reports": ["r"] * kept}, **kw)
        if counts:
            r["d3_report_counts"] = dict(zip(("conditional", "value", "other"), counts))
        return r
    x86 = [x("violation", "flagged", (2, 3, 4), 4), x("clean", "clean", (0, 0, 0)), x("violation", "clean"),
           x("clean", "flagged", (2, 0, 0), 1), x("violation", "error", (0, 0, 1), d3_fatal_signal=True),
           x("clean", "clean"), x("clean", "error", (0, 0, 2)), x("error", "error", (0, 0, 1)), x("violation", "error"),
           x("clean", None)]
    assert rm.x86_values(x86) == {"rq1_x86_cells": 10, "rq1_d1_d3_agree": 3, "rq1_d3_reports": 7,
                                  "rq1_d3_value_reports": 3, "rq1_d3_errors": 4, "rq1_d3_flagged_cells": 2,
                                  "rq1_d3_fatal_cells": 1, "rq1_d3_kept_reports": 5}


def test_counts_of_the_rq1_cells():
    # invalid cells and cells in which D1 and D2 disagree count apart, an expectation with a
    # source counts and is reproduced when its row says so, and a post-fix cell counts as a
    # violation whenever D1 does not give clean, whatever D3 gives. Each count differs from
    # those that another field gives.
    def c(code, valid=True, consistent=True, d1="clean", d3=None):
        return {"code": code, "valid": valid, "consistent": consistent, "d1": d1, "d3": d3}
    cases = [c(rm.PRE, valid=False, d1="violation", d3="flagged"), c(rm.PRE, valid=False),
             c(rm.PRE, consistent=False, d1="violation", d3="flagged"), c(rm.PRE, consistent=False),
             c(rm.PRE, consistent=False),
             c(rm.POST, d3="flagged"), c(rm.POST, d3="flagged"), c(rm.POST, d3="clean"), c(rm.POST, d1="violation", d3="clean"),
             c(rm.POST, d1="violation"), c(rm.POST, d1="violation"), c(rm.POST, d1="error", d3="error")]
    rows = [{"status": "reproduced"}, {"status": "differs"}, {"status": "no expectation"}, {"status": "reproduced"},
            {"status": "reproduced"}]
    assert rm.case_values(cases, rows) == {
        "rq1_cells": 12, "rq1_invalid": 2, "rq1_inconsistent": 3, "rq1_expectations": 4, "rq1_reproduced": 3,
        "rq1_postfix_cells": 7, "rq1_postfix_violations": 4, "rq1_postfix_d3_flagged": 2}


def test_counts_of_an_expectation_row():
    # a row counts the cells that it covers and among them those with a D1 violation, whatever
    # D3 gives and whether the cell is valid
    exp = dict(EXP, compilers=["c1", "c2", "c3"])
    recs = [cell("c1", ["-O1"], d1="violation", d3="clean"), cell("c1", ["-O2", "-x"], d1="clean", d3="flagged"),
            cell("c2", ["-O1"], d1="error", d3="clean"), cell("c2", ["-O2", "-x"], valid=False),
            cell("c3", ["-O1"], d1="violation", d3="clean")]
    row = rm.evaluate([exp], rm._index(recs))[0]
    assert (row["cells"], row["missing"], row["violations"]) == (5, 1, 3)


def test_prefix_cells_on_the_microcontroller_profiles():
    # a pre-fix cell with a D1 violation counts on its profile, with its level and compiler
    # in words, and neither a post-fix violation nor a clean pre-fix cell does
    def c(p, lv, comp, d1, code=rm.PRE):
        return {"code": code, "profile": p, "level": lv, "compiler": comp, "d1": d1}
    mcu = [c("m0plus", "-O3", "llvm-23.1.7", "violation"), c("m0plus", "-O2", "llvm-15.0.6", "violation"),
           c("m0plus", "-O1", "llvm-17.0.6", "clean"), c("m0plus", "-Os", "ubuntu-clang-18.1.3", "violation", rm.POST),
           c("m4", "-O2", "llvm-15.0.6", "clean"), c("m4", "-Oz", "llvm-17.0.6", "violation", rm.POST),
           c("rv32imc", "-O2", "llvm-15.0.6", "violation")]
    v = rm.prefix_values(mcu, ["m0plus", "m4", "rv32imc"])
    keys = ("violations", "cells", "levels", "compilers")
    assert [v[f"rq1_prefix_{k}_m0plus"] for k in keys] == [2, 3, "-O2 and -O3", "clang 15.0.6 and clang 23.1.7"]
    assert [v[f"rq1_prefix_{k}_m4"] for k in keys] == [0, 1, "none", "none"]
    assert [v[f"rq1_prefix_{k}_rv32imc"] for k in keys] == [1, 1, "-O2", "clang 15.0.6"]


def test_mirror_agreement():
    # a pre-fix microcontroller cell counts when the plain RQ2 cell of the mirror function with
    # its profile, compiler and level has its D1 verdict, and not when that verdict differs or
    # that cell is missing. Post-fix cells and cells with extra flags are left out.
    def case(lv, d1, code=rm.PRE, extra=()):
        return {"code": code, "profile": "m4", "compiler": "c", "level": lv, "extra": list(extra), "d1": d1}

    def mirror(lv, d1, **kw):
        return dict({"function": rm.MIRROR, "variant": "plain", "profile": "m4", "compiler": "c", "level": lv,
                     "extra": [], "d1": d1}, **kw)
    cells = [mirror("-O1", "violation"), mirror("-O2", "clean"), mirror("-O2", "violation", profile="m33"),
             mirror("-Os", "clean"), mirror("-Os", "violation", variant="asm_barrier"),
             mirror("-O3", "clean", function="ct_other"), mirror("-Oz", "clean", extra=["-fglobal-isel"])]
    mcu = [case("-O1", "violation"), case("-O2", "violation"), case("-O3", "clean"), case("-Os", "clean"),
           case("-Oz", "clean"), case("-O1", "clean", code=rm.POST), case("-O1", "violation", extra=["-fglobal-isel"])]
    assert rm.mirror_values(cells, mcu) == {"rq1_mirror_cells": 5, "rq1_mirror_agree": 2}


def test_globalisel_fallback_cells():
    # of the RQ1 cells built with -fglobal-isel, those whose fallback reports name a function
    cases = [{"extra": ["-fglobal-isel"], "globalisel_fallback_functions": ["f"]},
             {"extra": ["-fglobal-isel"], "globalisel_fallback_functions": []}, {"extra": ["-fglobal-isel"]},
             {"extra": [], "globalisel_fallback_functions": ["f"]}, {}]
    assert rm.globalisel_values(cases) == {"rq1_globalisel_cells": 3, "rq1_fallback_cells": 1}


def test_it_blocks_where_the_m0plus_branches():
    # a Cortex-M0+ cell with a violation counts for the Cortex-M4 (or the Cortex-M33) when the
    # plain cell of its function, compiler and level there has IT-block instructions, and not
    # when it has none or is missing, nor when the Cortex-M0+ cell has no violation or the
    # violation is on another profile
    def c(lv, p, d1="clean", pred=0, f="f", **kw):
        return dict({"function": f, "profile": p, "compiler": "c", "level": lv, "variant": "plain", "extra": [],
                     "d1": d1, "d2_predicated": pred}, **kw)
    cells = [c("-O1", "m0plus", "violation"), c("-O1", "m4", pred=2), c("-O1", "m33"),
             c("-O2", "m0plus", "violation"), c("-O2", "m4"), c("-O2", "m33", pred=3),
             c("-O3", "m0plus", "violation"), c("-O3", "m4", pred=1),
             c("-Os", "m0plus"), c("-Os", "m4", pred=4), c("-Os", "m33", pred=4),
             c("-O1", "m0plus", "violation", f="g"), c("-O1", "m4", pred=1, f="g", variant="asm_barrier"),
             c("-O1", "m33", pred=1, f="g", extra=["-fglobal-isel"]),
             c("-Oz", "rv32imc", "violation"), c("-Oz", "m4", pred=5), c("-Oz", "m33", pred=5)]
    assert rm.it_values(cells) == {"rq2_it_where_m0plus_branches_m4": 2, "rq2_it_where_m0plus_branches_m33": 1}


def test_rq3_pairs_and_the_cortex_m4_and_m33(tmp_path):
    # a pair of variants counts the cells that both ran, and among them those with the same
    # object and those with the same verdict, the variants count the cells of each function
    # with the object of the plain form, and the violations on the Cortex-M4 and the
    # Cortex-M33 count in the plain form and in every variant, and not those on the Cortex-M0+.
    # Invalid cells and cells in which D1 and D2 disagree count apart.
    import json
    a, av, vb, gm, ct = rm.BARRIERS + ("flags_gm", "flags_gm_ctgrep")
    m = {"rq2": {}, "rq3": {"functions": ["f", "g"], "compilers": ["c"], "profiles": ["m0plus", "m4", "m33"],
                            "levels": ["-O1"], "variants": [a, av, vb, gm, ct]}}
    V, C = "violation", "clean"
    # the verdict and the object of the plain form and of each variant (None: not run)
    table = {("f", "m0plus"): ((V, "p"), {a: (C, "a1"), av: (C, "a1"), vb: (C, "v1"), gm: (V, "p"), ct: (V, "p")}),
             ("f", "m4"): ((C, "p"), {a: (C, "p"), av: (V, "x"), vb: (C, "v2"), gm: (C, "p"), ct: (C, "q")}),
             ("f", "m33"): ((C, "p"), {a: (C, "p"), av: None, vb: (V, "w"), gm: (C, "p"), ct: (C, "p")}),
             ("g", "m0plus"): ((V, "p"), {a: (V, "b"), av: (V, "b"), vb: (C, "c"), gm: (V, "p"), ct: (V, "p")}),
             ("g", "m4"): ((V, "p"), {a: (C, "d"), av: (C, "d2"), vb: (V, "e"), gm: (V, "p"), ct: (V, "p")}),
             ("g", "m33"): ((C, "p"), {a: (C, "p"), av: (C, "p"), vb: (C, "p"), gm: (C, "p"), ct: None})}
    (tmp_path / "config").mkdir()
    (tmp_path / "results").mkdir()
    (tmp_path / "config" / "matrix.json").write_text(json.dumps(m))
    cells, prot = [], []
    for (f, p), ((d1, sha), variants) in table.items():
        base = {"function": f, "profile": p, "compiler": "c", "level": "-O1", "extra": [], "valid": True,
                "consistent": True, "code_size_object": 10, "insns_max": 20}
        cells.append(dict(base, variant="plain", d1=d1, object_sha256=sha))
        prot += [dict(base, variant=v, d1=x[0], object_sha256=x[1]) for v, x in variants.items() if x]
    # one invalid cell and two cells in which D1 and D2 disagree, none of them in the pair of
    # the two asm barriers
    marks = {(gm, "f", "m0plus"): {"valid": False}, (vb, "f", "m4"): {"consistent": False},
             (vb, "g", "m4"): {"consistent": False}}
    prot = [dict(r, **marks.get((r["variant"], r["function"], r["profile"]), {})) for r in prot]
    (tmp_path / "results" / "protections.jsonl").write_text("\n".join(json.dumps(r) for r in prot) + "\n")
    _, v = rm.rq3_outputs(tmp_path, cells)
    keys = ("pairs", "same_object", "differ_object", "same_verdict")
    assert [v[f"rq3_{k}_{a}_{av}"] for k in keys] == [5, 3, 2, 4]
    assert [v[f"rq3_{k}_{gm}_{ct}"] for k in keys] == [5, 4, 1, 5]
    assert [v[f"rq3_same_object_{x}_{f}"] for x in (a, av) for f in ("f", "g")] == [2, 1, 0, 1]
    assert v["rq3_violations_m4_m33"] == 6
    assert (v["rq3_cells"], v["rq3_invalid"], v["rq3_inconsistent"]) == (28, 1, 2)


def test_and_list():
    # the words that the README shows for the levels and compilers of the pre-fix extension
    assert rm._and_list([]) == "none"
    assert rm._and_list(["-O2"]) == "-O2"
    assert rm._and_list(["-O2", "-O3"]) == "-O2 and -O3"
    assert rm._and_list(["a", "b", "c"]) == "a, b and c"
