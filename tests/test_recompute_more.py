"""The recompute scripts must be able to fail: a wrong, missing or invalid cell gives
"differs" in the RQ1 comparison, and each key counts what it names, also where the logs
give all cells or none. The RQ1 page shows the verdict of every cell and the RQ3 page the
cost of every variant on every profile, and the whole pages of small matrices are those in
tests/golden/. The text of what the cells of an expectation show and the medians of the RQ3
costs have tests of their own."""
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
    # so do missing cells, also when every cell is missing
    assert status(full(d1="clean", unrun=unrun)[1:], exp) == "differs" and status([], exp) == "differs"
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


def test_observed_text_gives_the_words_of_each_detector_over_the_cells_present():
    # the RQ1 page gives what the cells show: each word of D1 and of D3 with its count, over
    # the cells present, and the smallest and largest numbers of listed and of never executed
    # conditional branches. Every count differs here, so that no part can take another's
    exp = dict(EXP, d2_conditional_branch_present=True)
    branches = [f"0x{a:x} je 0x40 [cond_branch]" for a in range(0x10, 0x24, 4)]
    cells = full()
    for c, d1, d3, listed, unrun in zip(cells, ("violation", "clean", "violation", "violation"),
                                        ("flagged", "clean", "clean", "flagged"), (4, 3, 5, 4), (2, 1, 3, 2)):
        c.update(d1=d1, d3=d3, d2_candidates=branches[:listed], d2_not_executed=branches[:unrun])
    row = rm.evaluate([exp], rm._index(cells))[0]
    assert row["observed"] == ("D1 clean in 1 of 4, violation in 3 of 4, D3 clean in 2 of 4, flagged in 2 of 4, "
                               "D2 lists 3 to 5 conditional branches per cell, "
                               "1 to 3 of them never executed in the D1 runs")
    assert rm.evaluate([dict(EXP)], rm._index(full()[1:]))[0]["observed"] == (
        "D1 violation in 3 of 3, D3 flagged in 3 of 3")


def test_no_expectation():
    exp = dict(EXP, d1="none")
    exp.pop("d3")
    assert status(full(), exp) == "no expectation"


def test_an_expectation_without_cells_differs():
    # an expectation that covers no cell, here because it names no compiler, is not reproduced
    assert status(full(), dict(EXP, compilers=[])) == "differs"


class _Echo(dict):
    """Values that give every key that they lack as <key>, so that a page shows which key
    stands where."""

    def __missing__(self, key):
        return f"<{key}>"


def _tables(page):
    """The rows of the tables of a page, by the title of their section and their first cell."""
    sections = {}
    for part in page.split("\n## ")[1:]:
        title, _, body = part.partition("\n")
        rows = {}
        for line in body.splitlines():
            if line.startswith("| ") and not line.startswith("|---"):
                cells = [x.strip() for x in line.strip().strip("|").split("|")]
                rows[cells[0]] = cells[1:]
        sections[title] = rows
    return sections


def test_rq1_page_gives_the_verdict_of_every_cell():
    # every cell of the RQ1 log has its verdict on docs/results/rq1.md: on x86-64 before and
    # after the fix with D3, on RV64 with and without GlobalISel, and on the microcontroller
    # profiles before and after the fix, where an entry lists the levels with a violation.
    # The verdicts are drawn at random with a fixed seed, so that a table that shows the
    # cells of another code, profile, compiler or flag set gives other entries
    import random
    rng = random.Random(26)
    matrix = {"profiles": ["m0plus", "rv32imc"], "compilers": ["llvm-15.0.6", "llvm-23.1.7"], "levels": rm.LEVELS}
    specs = []
    for code in (rm.PRE, rm.POST):
        for comp in matrix["compilers"]:
            for flags in (["-O1"], ["-O3", "-fno-vectorize"], ["-Os", "-mllvm --x86-cmov-converter=false"]):
                specs.append((code, "x86_64", comp, flags))
        for lv in rm.LEVELS:
            for extra in ([], ["-fglobal-isel"]):
                specs.append((code, "rv64", "ubuntu-clang-18.1.3", [lv] + extra))
            for p in matrix["profiles"]:
                for comp in matrix["compilers"]:
                    specs.append((code, p, comp, [lv]))
    cases = []
    for code, p, comp, flags in specs:
        r = {"code": code, "profile": p, "compiler": comp, "level": flags[0], "extra": flags[1:],
             "d1": rng.choice(("clean", "violation", "error"))}
        if p == "x86_64":
            r["d3"] = rng.choice(("clean", "flagged", "error"))
        cases.append(r)
    page = _tables(rm._markdown([], _Echo(), rm._index(cases), matrix, cases))
    fix = {rm.PRE: "before the fix", rm.POST: "after the fix"}
    rv64 = [(code, g) for code in (rm.PRE, rm.POST) for g in (False, True)]
    for r in cases:
        if r["profile"] == "x86_64":
            row = page[f"x86-64, every compiler and flag set, {fix[r['code']]}"][rm._flags_text([r["level"]] + r["extra"])]
            assert row[matrix["compilers"].index(r["compiler"])] == f"{r['d1']}, D3 {r['d3']}", r
        elif r["profile"] == "rv64":
            row = page["RV64IMAC, clang 18.1.3 (Ubuntu), with and without GlobalISel"][f"`{r['level']}`"]
            assert row[rv64.index((r["code"], bool(r["extra"])))] == r["d1"], r
        else:
            row = page[f"Extension to the microcontroller profiles, {fix[r['code']]}"][rm.PROFILE_LABEL[r["profile"]]]
            shown = row[matrix["compilers"].index(r["compiler"])].split()
            assert (f"`{r['level']}`" in shown) == (r["d1"] == "violation"), r


def test_rq3_page_gives_the_cost_of_every_variant_on_every_profile():
    # docs/results/rq3.md gives, for every variant, measure and profile, the median and the
    # largest change and the function with the largest change, each in its row and column
    import json
    from collections import Counter
    m = json.loads((ROOT / "config" / "matrix.json").read_text())["rq3"]
    page = rm._rq3_markdown(m, ["plain"] + m["variants"], Counter(), _Echo(), {f: "all removed" for f in m["functions"]})
    cost, largest = page.split("## Cost against the plain form", 1)[1].split("Function with the largest change", 1)
    for var in m["variants"]:
        for meas, key in (("code size", "size"), ("executed instructions", "insns")):
            row = " | ".join(f"<rq3_{key}_median_{var}_{p}> (max <rq3_{key}_max_{var}_{p}>)" for p in m["profiles"])
            assert f"| {rm.VARIANT_LABEL[var]} | {meas} | {row} |" in cost.splitlines(), (var, meas)
            row = " | ".join(f"`<rq3_{key}_max_function_{var}_{p}>`" for p in m["profiles"])
            assert f"| {rm.VARIANT_LABEL[var]} | {meas} | {row} |" in largest.splitlines(), (var, meas)


def test_outputs_give_the_fallback_cells_of_both_functions(monkeypatch):
    # rq1_fallback_cells_invntt and rq1_fallback_cells_poly_frommsg are the counts that
    # fallback_cells gives for their function over every RQ1 cell
    calls = []
    counts = {"invntt": 3, "poly_frommsg": 5}
    monkeypatch.setattr(rm, "fallback_cells", lambda cases, name: calls.append((len(cases), name)) or counts[name])
    _, v = rm.outputs(ROOT)
    n = len(rm._load(ROOT / "results" / "cases.jsonl"))
    assert (v["rq1_fallback_cells_invntt"], v["rq1_fallback_cells_poly_frommsg"]) == (3, 5)
    assert n > 0 and sorted(calls) == [(n, "invntt"), (n, "poly_frommsg")]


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


def _rq3(tmp_path, functions, profiles, levels, variants, table):
    # write the matrix and the RQ3 log of `table`, which maps (function, profile, level) to
    # the fields of the plain cell and of each variant, and return the values of the keys.
    # Every cell has the same object, size and instruction count unless the table says otherwise.
    import json
    m = {"rq2": {}, "rq3": {"functions": functions, "compilers": ["c"], "profiles": profiles, "levels": levels,
                            "variants": variants}}
    (tmp_path / "config").mkdir(exist_ok=True)
    (tmp_path / "results").mkdir(exist_ok=True)
    (tmp_path / "config" / "matrix.json").write_text(json.dumps(m))
    cells, prot = [], []
    for (f, p, lv), (plain, by_variant) in table.items():
        base = {"function": f, "profile": p, "compiler": "c", "level": lv, "extra": [], "valid": True,
                "consistent": True, "object_sha256": "p", "code_size_object": 10, "insns_max": 20}
        cells.append(dict(base, variant="plain", **plain))
        prot += [dict(base, variant=v, **x) for v, x in by_variant.items()]
    (tmp_path / "results" / "protections.jsonl").write_text("\n".join(json.dumps(r) for r in prot) + "\n")
    return rm.rq3_outputs(tmp_path, cells)[1]


def test_rq3_counts_invalid_and_inconsistent_cells_and_compares_the_verdict_words(tmp_path):
    # invalid variant cells and those in which D1 and D2 disagree count apart, also a cell
    # that is both, and two cells have the same verdict only when D1 gives the same word: an
    # error is not the same verdict as a clean cell, for a variant against the plain form,
    # for two barriers against each other and for all barriers together
    a, b = "asm_barrier", "asm_volatile_barrier"
    v = _rq3(tmp_path, ["f"], ["m0plus"], rm.LEVELS, [a, b], {
        ("f", "m0plus", "-O1"): ({"d1": "clean"}, {a: {"d1": "error", "valid": False, "consistent": False},
                                                    b: {"d1": "clean"}}),
        ("f", "m0plus", "-O2"): ({"d1": "error"}, {a: {"d1": "clean", "consistent": False}, b: {"d1": "error"}}),
        ("f", "m0plus", "-O3"): ({"d1": "violation"}, {a: {"d1": "violation", "valid": False}, b: {"d1": "violation"}}),
        ("f", "m0plus", "-Os"): ({"d1": "clean"}, {a: {"d1": "clean"}, b: {"d1": "clean"}}),
        ("f", "m0plus", "-Oz"): ({"d1": "error"}, {a: {"d1": "error"}, b: {"d1": "clean"}})})
    assert (v["rq3_invalid"], v["rq3_inconsistent"]) == (2, 2)
    assert (v[f"rq3_same_verdict_{a}"], v[f"rq3_same_verdict_{b}"], v[f"rq3_same_verdict_{a}_{b}"]) == (3, 4, 2)
    assert v["rq3_barrier_same_verdict"] == 2


def test_rq3_counts_of_each_barrier(tmp_path):
    # the barriers have violations of their own on the two profiles, (0, 0), (2, 0) and
    # (2, 3), and remove, keep and introduce violations in numbers of their own, so that a
    # key that reads another barrier gives another value. The flag variant changes the object of one cell without changing
    # its size or its instruction count, and that cell alone gives its changed functions and levels.
    V, C = {"d1": "violation"}, {"d1": "clean"}

    def row(plain, *barriers, gm=None):
        return plain, dict(zip(rm.BARRIERS, barriers), flags_gm=gm or plain)
    table = {("f", "m0plus", "-O1"): row(V, C, V, V), ("f", "m0plus", "-O2"): row(V, C, C, C, gm=dict(V, object_sha256="q")),
             ("f", "m0plus", "-O3"): row(C, C, V, V), ("f", "m4", "-O1"): row(V, C, C, V),
             ("f", "m4", "-O2"): row(C, C, C, V), ("f", "m4", "-O3"): row(C, C, C, V)}
    table.update({("g", p, lv): row(C, C, C, C) for p in ("m0plus", "m4") for lv in ("-O1", "-O2", "-O3")})
    v = _rq3(tmp_path, ["f", "g"], ["m0plus", "m4"], ["-O1", "-O2", "-O3"], list(rm.BARRIERS) + ["flags_gm"], table)
    assert [v[f"rq3_violations_{x}_{p}"] for x in ("plain",) + tuple(rm.BARRIERS) for p in ("m0plus", "m4")] \
        == [2, 1, 0, 0, 2, 0, 2, 3]
    assert [v[f"rq3_{k}_{x}"] for k in ("removed", "kept", "introduced") for x in rm.BARRIERS] \
        == [3, 2, 1, 0, 1, 2, 0, 1, 3]
    assert [v[f"rq3_changed_{k}_flags_gm"] for k in ("functions", "levels")] == ["f", "-O2"]
    assert {v[f"rq3_changed_{k}_{x}"] for k in ("functions", "levels") for x in rm.BARRIERS} == {"none"}


def test_rq3_changed_functions_and_levels_over_profiles_and_compilers(tmp_path):
    # the S3 variant changes the object of a cell of f on the first profile with the first
    # compiler at -O1 and of one of g on the second profile with the second compiler at -O2,
    # so that the changed functions and levels read on one profile or with one compiler differ
    import json
    m = {"rq2": {}, "rq3": {"functions": ["f", "g"], "compilers": ["c1", "c2"], "profiles": ["m0plus", "rv32imc"],
                            "levels": ["-O1", "-O2"], "variants": ["asm_barrier", "flags_gm"]}}
    (tmp_path / "config").mkdir()
    (tmp_path / "results").mkdir()
    (tmp_path / "config" / "matrix.json").write_text(json.dumps(m))
    cells, prot = [], []
    for f in ("f", "g"):
        for p in ("m0plus", "rv32imc"):
            for c in ("c1", "c2"):
                for lv in ("-O1", "-O2"):
                    base = {"function": f, "profile": p, "compiler": c, "level": lv, "extra": [], "valid": True,
                            "consistent": True, "d1": "clean", "object_sha256": "p", "code_size_object": 10,
                            "insns_max": 20}
                    cells.append(dict(base, variant="plain"))
                    changed = (f, p, c, lv) in (("f", "m0plus", "c1", "-O1"), ("g", "rv32imc", "c2", "-O2"))
                    prot += [dict(base, variant="asm_barrier"), dict(base, variant="flags_gm", object_sha256="q" if changed else "p")]
    (tmp_path / "results" / "protections.jsonl").write_text("\n".join(json.dumps(r) for r in prot) + "\n")
    v = rm.rq3_outputs(tmp_path, cells)[1]
    assert [v["rq3_changed_functions_flags_gm"], v["rq3_changed_levels_flags_gm"], v["rq3_same_object_flags_gm"]] \
        == ["f, g", "-O1, -O2", 14]


def test_rq3_flag_variants_count_what_they_remove(tmp_path):
    # the S3 flags remove one violation of the plain form and the S3 and S4 flags two, and
    # neither introduces one
    V, C = {"d1": "violation"}, {"d1": "clean"}
    table = {("f", "m0plus", "-O1"): (V, {"asm_barrier": V, "flags_gm": C, "flags_gm_ctgrep": C}),
             ("f", "m0plus", "-O2"): (V, {"asm_barrier": V, "flags_gm": V, "flags_gm_ctgrep": C}),
             ("f", "m0plus", "-O3"): (V, {"asm_barrier": V, "flags_gm": V, "flags_gm_ctgrep": V})}
    v = _rq3(tmp_path, ["f"], ["m0plus"], ["-O1", "-O2", "-O3"], ["asm_barrier", "flags_gm", "flags_gm_ctgrep"], table)
    assert [v[f"rq3_{k}_{x}"] for x in ("flags_gm", "flags_gm_ctgrep") for k in ("removed", "kept", "introduced")] \
        == [1, 2, 0, 2, 1, 0]


def test_rq3_the_weakest_barrier_decides(tmp_path):
    # a function counts as all, some or none removed by what the barrier that leaves the most
    # of its violations leaves. The barriers disagree on most functions, so that the best
    # barrier, the first barrier alone or the sum over the barriers gives other counts, and
    # the three counts differ from each other.
    V, C = {"d1": "violation"}, {"d1": "clean"}
    # per function, the verdicts of each barrier at -O1 and -O2, where the plain form has a
    # violation at both
    keeps = {"a1": ((C, C), (C, C), (C, C)), "s1": ((V, C), (C, C), (C, C)), "s2": ((C, C), (C, C), (C, V)),
             "n1": ((C, C), (V, V), (C, V)), "n2": ((V, V), (V, C), (V, V)), "n3": ((V, V), (V, V), (V, V))}
    table = {(f, "m0plus", lv): (V, {b: verdicts[i][j] for i, b in enumerate(rm.BARRIERS)})
             for f, verdicts in keeps.items() for j, lv in enumerate(("-O1", "-O2"))}
    v = _rq3(tmp_path, list(keeps), ["m0plus"], ["-O1", "-O2"], list(rm.BARRIERS), table)
    assert [v[f"rq3_barrier_functions_{w}"] for w in ("all", "some", "none")] == [1, 2, 3]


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


def test_rq3_largest_increase_and_its_function(tmp_path):
    # the largest increase in code size and in executed instructions on a profile and the
    # function of that cell: on the Cortex-M0+ f has the largest size and g the largest
    # instruction count, neither in the last cell, and the Cortex-M4 has larger increases
    a = "asm_barrier"
    table = {("f", "m0plus", "-O1"): ({}, {a: {"code_size_object": 15, "insns_max": 22}}),
             ("g", "m0plus", "-O1"): ({}, {a: {"code_size_object": 12, "insns_max": 31}}),
             ("h", "m0plus", "-O1"): ({}, {a: {"code_size_object": 11, "insns_max": 21}}),
             ("h", "m4", "-O1"): ({}, {a: {"code_size_object": 40, "insns_max": 80}})}
    v = _rq3(tmp_path, ["f", "g", "h"], ["m0plus", "m4"], ["-O1"], [a], table)
    keys = ("size_max", "size_max_function", "insns_max", "insns_max_function")
    assert [v[f"rq3_{k}_{a}_m0plus"] for k in keys] == ["+50.0%", "f", "+55.0%", "g"]
    assert [v[f"rq3_{k}_{a}_m4"] for k in keys] == ["+300.0%", "h", "+300.0%", "h"]


def test_rq3_cost_is_the_median_over_the_cells_of_a_profile(tmp_path):
    # the median of an even number of cells is the mean of the middle two and that of an odd
    # number the middle one, both different here from the mean of all cells. A cell that
    # lacks the variant counts in neither
    a = "asm_barrier"

    def cell(size, insns):
        return {"code_size_object": size, "insns_max": insns}
    plain = cell(100, 100)
    table = {("f", "m0plus", "-O1"): (plain, {a: cell(110, 200)}), ("f", "m0plus", "-O2"): (plain, {a: cell(140, 115)}),
             ("g", "m0plus", "-O1"): (plain, {a: cell(120, 105)}), ("g", "m0plus", "-O2"): (plain, {a: cell(180, 125)}),
             ("f", "m4", "-O1"): (plain, {a: cell(110, 130)}), ("f", "m4", "-O2"): (plain, {a: cell(120, 110)}),
             ("g", "m4", "-O1"): (plain, {a: cell(160, 170)}), ("g", "m4", "-O2"): (plain, {})}
    v = _rq3(tmp_path, ["f", "g"], ["m0plus", "m4"], ["-O1", "-O2"], [a], table)
    keys = ("size_median", "size_max", "insns_median", "insns_max")
    assert [v[f"rq3_{k}_{a}_m0plus"] for k in keys] == ["+30.0%", "+80.0%", "+20.0%", "+100.0%"]
    assert [v[f"rq3_{k}_{a}_m4"] for k in keys] == ["+20.0%", "+60.0%", "+30.0%", "+70.0%"]


def test_primer_values_come_from_the_one_cell_of_the_example():
    # the primer quotes the plain cell of ct_sel_and_or with clang 23.1.7 at -O2 on each
    # profile. Cells that differ from it in one field each come after it with values of
    # their own, so that a condition left out takes their values
    def cell(profile, n, **kw):
        return dict({"function": "ct_sel_and_or", "compiler": "llvm-23.1.7", "level": "-O2", "variant": "plain",
                     "profile": profile, "d1": "violation", "insns_min": n, "insns_max": n + 1,
                     "d1_divergence": {"branch_addr": 0x10000 + n, "next_addrs": [0x20000 + n, 0x30000 + n]}}, **kw)
    target = [cell("m0plus", 4), cell("m4", 5, d1="clean", insns_max=5, d1_divergence=None), cell("rv32imc", 6)]
    others = []
    for i, change in enumerate(({"function": "ct_sel_xor"}, {"compiler": "llvm-15.0.6"}, {"level": "-O3"},
                                {"variant": "asm_barrier"}, {"extra": ["-fno-vectorize"]})):
        others += [cell(p, 100 + 10 * i + j, **change) for j, p in enumerate(("m0plus", "m4", "rv32imc"))]
    assert rm.primer_values(target + others) == {
        "primer_d1_m0plus": "violation", "primer_branch_m0plus": "0x10004", "primer_next_m0plus": "0x20004 and 0x30004",
        "primer_insns_m0plus": "4 or 5", "primer_d1_m4": "clean", "primer_insns_m4": "5",
        "primer_d1_rv32imc": "violation", "primer_branch_rv32imc": "0x10006", "primer_next_rv32imc": "0x20006 and 0x30006",
        "primer_insns_rv32imc": "6 or 7"}


def groups(*kinds):
    """The cells of each kind 2**i times, i its place in the list, so that every set of kinds
    gives a count of its own: a key that reads another field than its own then gives another
    count, unless that field holds in exactly the same kinds of cell."""
    return [dict(k) for i, k in enumerate(kinds) for _ in range(2 ** i)]


def test_facts_over_all_logs():
    plain = {"harness": "0.8.0", "isa_problems": [], "globalisel_fallback": False, "flags": ["-O2", "-mcpu=cortex-m33"],
             "d2_candidates": ["0x10 bl 0x40 [call]", "0x14 bx r3 [indirect]"], "d1_runs": 30,
             "compiler": "llvm-17.0.6", "cc1_codegen": ["-cc1", "-mllvm", "-x"]}
    benign = ["-cc1", "-mllvm", "-treat-scalable-fixed-error-as-warning"]
    assert rm.log_values([plain]) == {"logs_cells": 1, "runs_min": 30, "runs_max": 30, "logs_harness": "0.8.0",
                                      "logs_isa_problem_cells": 0, "logs_wrong_output_cells": 0,
                                      "logs_input_changed_cells": 0, "logs_undecoded_cells": 0,
                                      "logs_fallback_reached_cells": 0, "logs_blx_cells": 0, "logs_cmse_cells": 0,
                                      "logs_benign_option_cells": 0, "logs_benign_option_other_cells": 0}
    records = groups(dict(plain, d1_runs=54),                                    # 1 cell
                     dict(plain, isa_problems=["g: D2 decoded 4 of 8 code bytes"]), # 2 cells
                     dict(plain, isa_problems=["mul is not in RV32IMC", "divu is not in RV32IMC"]),  # 4
                     dict(plain, output_mismatches=["run 1: input buffer a changed"]),  # 8
                     dict(plain, output_mismatches=["run 1: buffer out differs"]),  # 16
                     dict(plain, d3_output_mismatches=2),                         # 32
                     dict(plain, d3_output_mismatches=0),                         # 64, no wrong output
                     dict(plain, d2_candidates=["0x10 blxne sb [cond_branch]"]),  # 128
                     dict(plain, globalisel_fallback=True),                       # 256
                     dict(plain, flags=["-O2", "-mcmse"]),                        # 512
                     dict(plain, harness="0.7.0", d1_runs=27),                    # 1024
                     dict(plain, compiler="llvm-15.0.6", cc1_codegen=benign),     # 2048
                     dict(plain, cc1_codegen=benign),                             # 4096, another compiler
                     dict(plain, compiler="llvm-15.0.6", cc1_codegen=benign[::2]),  # 8192, not after -mllvm
                     dict(plain, compiler="ubuntu-clang-18.1.3", cc1_codegen=benign))  # 16384
    assert rm.log_values(records) == {"logs_cells": 32767, "runs_min": 27, "runs_max": 54, "logs_harness": "0.7.0, 0.8.0",
                                      "logs_isa_problem_cells": 2 + 4, "logs_wrong_output_cells": 8 + 16 + 32,
                                      "logs_input_changed_cells": 8, "logs_undecoded_cells": 2,
                                      "logs_fallback_reached_cells": 256, "logs_blx_cells": 128, "logs_cmse_cells": 512,
                                      "logs_benign_option_cells": 2048 + 4096 + 16384,
                                      "logs_benign_option_other_cells": 4096 + 16384}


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
                # each barrier reaches a helper that the other two do not reach, so that no
                # barrier or pair of barriers alone gives the keys over the barriers. The
                # three barriers and the flag variant reach helpers in 1, 2, 3 and 4 cells, so
                # that a count that reads another variant gives another value. The flag
                # variant, in every cell, must not count over the barriers.
                b0, b1, b2 = rm.BARRIERS
                reach = {("f", "m0plus"): {b1: ["__aeabi_lmul"], b2: ["__aeabi_lmul"]},
                         ("g", "m0plus"): {b0: ["__aeabi_idiv"]},
                         ("g", "m4"): {b1: ["__aeabi_uidiv"], b2: ["__aeabi_lmul"]},
                         ("f", "m4"): {b2: ["__aeabi_uldivmod"]}}[(f, p)]
                reach = ["__aeabi_ldivmod"] if v == "flags_gm" else reach.get(v, [])
                prot.append(dict(base, variant=v, d2_reachable=reach))
    (tmp_path / "results" / "protections.jsonl").write_text("\n".join(json.dumps(r) for r in prot) + "\n")
    _, v = rm.rq3_outputs(tmp_path, cells)
    assert (v["rq3_helper_callers_barriers"], v["rq3_helper_profiles_barriers"], v["rq3_helper_functions_barriers"]) \
        == ("f, g", "Cortex-M0+, Cortex-M4", "__aeabi_idiv, __aeabi_lmul, __aeabi_uidiv, __aeabi_uldivmod")
    assert [v[f"rq3_helper_cells_{x}"] for x in m["rq3"]["variants"]] == [1, 2, 3, 4]
    assert [v[f"rq3_helper_functions_{x}"] for x in m["rq3"]["variants"]] == [
        "__aeabi_idiv", "__aeabi_lmul, __aeabi_uidiv", "__aeabi_lmul, __aeabi_uldivmod", "__aeabi_ldivmod"]


def test_log_facts_cover_all_three_logs(monkeypatch):
    # the facts over all logs are computed from every cell of the three logs of the
    # repository, and so is the count of the cells of a function (cells_ct_minmax)
    seen, counted = [], []
    log_values, function_cells = rm.log_values, rm.function_cells
    monkeypatch.setattr(rm, "log_values", lambda records: seen.extend(records) or log_values(records))
    monkeypatch.setattr(rm, "function_cells", lambda name, *logs: counted.append(logs) or function_cells(name, *logs))
    rm.outputs(ROOT)
    logs = [rm._load(ROOT / "results" / name) for name in ("cells.jsonl", "cases.jsonl", "protections.jsonl")]
    assert all(logs) and sorted(r["cell_id"] for r in seen) == sorted(r["cell_id"] for log in logs for r in log)
    assert [sorted(r["cell_id"] for r in log) for log in counted[0]] == [sorted(r["cell_id"] for r in log) for log in logs]


def test_facts_of_the_x86_cells():
    # D1 and D3 agree where D1 reports a violation and D3 flags, or both are clean, not where
    # D3 ends in an error or did not run. Every report of the conditional and the value kind
    # counts, not one of another kind nor only the reports that a cell keeps, and a D3 error
    # counts apart from a fatal signal.
    def x(d1, d3, counts=None, kept=0, **kw):
        r = dict({"d1": d1, "d3": d3, "d3_reports": ["r"] * kept}, **kw)
        if counts:
            r["d3_report_counts"] = dict(zip(("conditional", "value", "other"), counts))
        return r
    x86 = groups(x("violation", "flagged", (2, 5, 0), 2),                       # 1 cell
                 x("clean", "clean", (0, 0, 0)),                                 # 2 cells
                 x("violation", "clean"),                                        # 4
                 x("clean", "flagged", (1, 0, 0)),                               # 8, no kept report
                 x("violation", "error", (1, 0, 1), d3_fatal_signal=True),       # 16
                 x("clean", "error", (0, 0, 0)),                                 # 32, no report of another kind
                 x("error", "error", (0, 0, 2)),                                 # 64
                 x("clean", None))                                               # 128, D3 did not run
    assert rm.x86_values(x86) == {"rq1_x86_cells": 255, "rq1_d1_d3_agree": 1 + 2, "rq1_d3_reports": 7 + 8 + 16,
                                  "rq1_d3_value_reports": 5, "rq1_d3_errors": 16 + 32 + 64,
                                  "rq1_d3_flagged_cells": 1 + 8, "rq1_d3_fatal_cells": 16, "rq1_d3_kept_reports": 2}


def test_counts_of_the_rq1_cells():
    # invalid cells and cells in which D1 and D2 disagree count apart, and an invalid cell in
    # which they disagree counts in both, an expectation with a
    # source counts and is reproduced when its row says so, and a post-fix cell counts as a
    # violation whenever D1 does not give clean, whatever D3 gives
    def c(code, valid=True, consistent=True, d1="clean", d3=None):
        return {"code": code, "valid": valid, "consistent": consistent, "d1": d1, "d3": d3}
    cases = groups(c(rm.PRE, valid=False, d1="violation", d3="flagged"),         # 1 cell
                   c(rm.PRE, valid=False),                                       # 2 cells
                   c(rm.PRE, consistent=False, d1="violation", d3="flagged"),    # 4
                   c(rm.PRE, consistent=False),                                  # 8
                   c(rm.POST, d3="flagged"),                                     # 16
                   c(rm.POST, d3="clean"),                                       # 32
                   c(rm.POST, d1="violation", d3="clean"),                       # 64
                   c(rm.POST, d1="error", d3="error"),                           # 128
                   c(rm.POST, d1="violation"),                                   # 256
                   c(rm.PRE, valid=False, consistent=False))                     # 512
    rows = [{"status": s} for s in ["reproduced", "differs", "no expectation", "reproduced", "reproduced",
                                    "no expectation", "reproduced", "differs", "no expectation", "reproduced"]]
    assert rm.case_values(cases, rows) == {
        "rq1_cells": 1023, "rq1_invalid": 1 + 2 + 512, "rq1_inconsistent": 4 + 8 + 512, "rq1_expectations": 7,
        "rq1_reproduced": 5,
        "rq1_postfix_cells": 16 + 32 + 64 + 128 + 256, "rq1_postfix_violations": 64 + 128 + 256,
        "rq1_postfix_d3_flagged": 16}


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
    # in words, and neither a post-fix violation nor a pre-fix cell that is clean or ends in
    # an error does
    def c(p, lv, comp, d1, code=rm.PRE):
        return {"code": code, "profile": p, "level": lv, "compiler": comp, "d1": d1}
    mcu = groups(c("m0plus", "-O3", "llvm-23.1.7", "violation"),                 # 1 cell
                 c("m0plus", "-O2", "llvm-15.0.6", "violation"),                 # 2 cells
                 c("m0plus", "-O1", "llvm-17.0.6", "clean"),                     # 4
                 c("m0plus", "-Os", "ubuntu-clang-18.1.3", "violation", rm.POST),  # 8
                 c("m4", "-O2", "llvm-15.0.6", "violation"),                     # 16
                 c("m4", "-Oz", "llvm-17.0.6", "violation", rm.POST),            # 32
                 c("rv32imc", "-O2", "llvm-15.0.6", "violation"),                # 64
                 c("m0plus", "-Oz", "llvm-15.0.6", "error"),                     # 128
                 c("rv32imc", "-O1", "llvm-17.0.6", "clean"),                    # 256
                 c("rv32imc", "-Os", "llvm-23.1.7", "clean", rm.POST),           # 512
                 c("m33", "-O1", "llvm-17.0.6", "violation"),                    # 1024
                 c("x", "-Oz", "llvm-23.1.7", "clean"))                          # 2048, a profile without one
    v = rm.prefix_values(mcu, ["m0plus", "m4", "m33", "rv32imc", "x"])
    keys = ("violations", "cells", "levels", "compilers")
    assert [v[f"rq1_prefix_{k}_m0plus"] for k in keys] == [1 + 2, 1 + 2 + 4 + 128, "-O2 and -O3",
                                                           "clang 15.0.6 and clang 23.1.7"]
    assert [v[f"rq1_prefix_{k}_m4"] for k in keys] == [16, 16, "-O2", "clang 15.0.6"]
    assert [v[f"rq1_prefix_{k}_m33"] for k in keys] == [1024, 1024, "-O1", "clang 17.0.6"]
    assert [v[f"rq1_prefix_{k}_x"] for k in keys] == [0, 2048, "none", "none"]
    assert [v[f"rq1_prefix_{k}_rv32imc"] for k in keys] == [64, 64 + 256, "-O2", "clang 15.0.6"]


def test_mirror_agreement():
    # a pre-fix microcontroller cell counts when the plain RQ2 cell of the mirror function with
    # its profile, compiler and level has its D1 verdict, and not when that verdict differs or
    # that cell is missing. Post-fix cells and cells with extra flags are left out. Each cell
    # that a filter leaves out would add an agreement, so that leaving out two filters gives
    # another count as well
    def case(lv, d1, code=rm.PRE, extra=()):
        return {"code": code, "profile": "m4", "compiler": "c", "level": lv, "extra": list(extra), "d1": d1}

    def mirror(lv, d1, **kw):
        return dict({"function": rm.MIRROR, "variant": "plain", "profile": "m4", "compiler": "c", "level": lv,
                     "extra": [], "d1": d1}, **kw)
    cells = [mirror("-O1", "violation"), mirror("-O2", "clean"), mirror("-O2", "violation", profile="m33"),
             mirror("-Os", "violation"), mirror("-Os", "clean", variant="asm_barrier"),
             mirror("-O3", "clean", function="ct_other"), mirror("-Oz", "clean", extra=["-fglobal-isel"])]
    mcu = [case("-O1", "violation"), case("-O2", "violation"), case("-O3", "clean"), case("-Os", "clean"),
           case("-Oz", "clean"), case("-O1", "clean", code=rm.POST), case("-O1", "violation", extra=["-fglobal-isel"])]
    assert rm.mirror_values(cells, mcu) == {"rq1_mirror_cells": 5, "rq1_mirror_agree": 1}


def test_cells_of_a_function_over_all_logs():
    # the cells of the function in every log given, and of no other function
    logs = ([{"function": "f"}, {"function": "g"}], [{"function": "f"}], [{"function": "f"}, {"function": "f"}, {}])
    assert rm.function_cells("f", *logs) == 4 and rm.function_cells("g", *logs) == 1


def test_globalisel_fallback_cells():
    # of the RQ1 cells built with -fglobal-isel, wherever it stands among their extra flags,
    # those whose fallback reports name a function
    def g(extra=None, functions=None):
        r = {} if extra is None else {"extra": extra}
        return r if functions is None else dict(r, globalisel_fallback_functions=functions)
    cases = groups(g(["-fglobal-isel"], ["f"]),                                  # 1 cell
                   g(["-fglobal-isel"], []),                                     # 2 cells
                   g(["-fglobal-isel"]),                                         # 4
                   g([], ["f"]),                                                 # 8
                   g(),                                                          # 16
                   g(["-mno-unaligned-access", "-fglobal-isel"], ["g", "h"]),    # 32
                   g(["-fglobal-isel", "-fno-jump-tables"], []),                 # 64
                   g(["-fno-jump-tables"], ["f"]))                               # 128
    assert rm.globalisel_values(cases) == {"rq1_globalisel_cells": 1 + 2 + 4 + 32 + 64, "rq1_fallback_cells": 1 + 32}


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


def test_rq3_page_of_a_small_matrix():
    # the whole page for two functions, profiles and variants, with stand-in counts that
    # differ for every variant of a function and profile and a value of its own for every
    # key (shown as <key>), is the text in tests/golden/rq3.txt, which was checked by reading
    from collections import Counter
    m = {"functions": ["ct_one", "ct_two"], "profiles": ["m0plus", "m4"], "compilers": ["llvm-15.0.6"],
         "levels": ["-O1", "-O2", "-O3"], "variants": ["asm_barrier", "flags_gm"]}
    variants = ["plain"] + m["variants"]
    viol = Counter({(v, f, p): (i + 2 * j + k + 1) % 4 for i, v in enumerate(variants)
                    for j, f in enumerate(m["functions"]) for k, p in enumerate(m["profiles"])})
    per_fn = {f: f"<barriers of {f}>" for f in m["functions"]}
    page = rm._rq3_markdown(m, variants, viol, _Echo(), per_fn)
    assert page == (ROOT / "tests" / "golden" / "rq3.txt").read_text()


def test_rq1_page_of_a_small_matrix():
    # the whole page for three expectations and the cells of two profiles, compilers and
    # levels, one RV64 cell missing, with a value of its own for every key (shown as <key>)
    # and verdicts that differ between neighbouring cells, is the text in
    # tests/golden/rq1.txt, which was checked by reading
    pre, post = rm.PRE, rm.POST
    matrix = {"profiles": ["m0plus", "rv32imc"], "compilers": ["llvm-15.0.6", "llvm-23.1.7"], "levels": ["-O1", "-O2"]}
    exps = [{"id": "E1", "code": pre, "profile": "x86_64", "compilers": ["llvm-15.0.6", "llvm-23.1.7"],
             "flags": [["-O1"], ["-O2", "-fno-vectorize"]], "d1": "violation", "d3": "flagged", "source": "<source of E1>"},
            {"id": "E2", "code": post, "profile": "rv64", "compilers": ["ubuntu-clang-18.1.3"], "flags": [["-O2"]],
             "d1": "none", "d2_conditional_branch_present": True, "source": "<source of E2>"},
            {"id": "E3", "code": pre, "profile": "m0plus", "compilers": ["llvm-23.1.7"], "flags": [["-O1"]],
             "d1": "clean", "source": "<source of E3>"}]
    rows = [{"id": e["id"], "expectation": e, "observed": f"<observed for {e['id']}>", "status": f"<status of {e['id']}>"}
            for e in exps]
    specs = []
    for code, sets in ((pre, (["-O1"], ["-O2", "-fno-vectorize"])), (post, (["-O1"], ["-Os"]))):
        specs += [(code, "x86_64", c, f) for f in sets for c in matrix["compilers"]]
        specs += [(code, "rv64", "ubuntu-clang-18.1.3", [lv] + g) for lv in matrix["levels"]
                  for g in ([], ["-fglobal-isel"])]
        specs += [(code, p, c, [lv]) for p in matrix["profiles"] for c in matrix["compilers"] for lv in matrix["levels"]]
    specs.remove((post, "rv64", "ubuntu-clang-18.1.3", ["-O2", "-fglobal-isel"]))
    # the levels with a violation of each microcontroller entry, different for every code,
    # profile and compiler, and the other cells clean or an error, which no entry lists
    mcu = {(pre, "m0plus", "llvm-15.0.6"): ["-O1"], (pre, "m0plus", "llvm-23.1.7"): ["-O2"],
           (pre, "rv32imc", "llvm-15.0.6"): ["-O1", "-O2"], (pre, "rv32imc", "llvm-23.1.7"): [],
           (post, "m0plus", "llvm-15.0.6"): [], (post, "m0plus", "llvm-23.1.7"): ["-O1", "-O2"],
           (post, "rv32imc", "llvm-15.0.6"): ["-O2"], (post, "rv32imc", "llvm-23.1.7"): ["-O1"]}
    words = ("violation", "clean", "error", "violation", "clean")
    cases = []
    for i, (code, p, c, flags) in enumerate(specs):
        r = {"code": code, "profile": p, "compiler": c, "level": flags[0], "extra": flags[1:], "d1": words[i % 5]}
        if p == "x86_64":
            r["d3"] = ("clean", "flagged")[i % 2]
        if p in matrix["profiles"]:
            r["d1"] = "violation" if flags[0] in mcu[(code, p, c)] else ("clean", "error")[i % 2]
        cases.append(r)
    page = rm._markdown(rows, _Echo(), rm._index(cases), matrix, cases)
    assert page == (ROOT / "tests" / "golden" / "rq1.txt").read_text()

