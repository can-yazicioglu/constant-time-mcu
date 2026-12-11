"""The RQ1 comparison must be able to fail: a wrong, missing or invalid cell gives "differs"."""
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


def test_and_list():
    # the words that the README shows for the levels and compilers of the pre-fix extension
    assert rm._and_list([]) == "none"
    assert rm._and_list(["-O2"]) == "-O2"
    assert rm._and_list(["-O2", "-O3"]) == "-O2 and -O3"
    assert rm._and_list(["a", "b", "c"]) == "a, b and c"
