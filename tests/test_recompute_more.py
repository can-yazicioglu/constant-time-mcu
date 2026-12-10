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
    assert status(full(d1="clean"), exp) == "reproduced"
    assert status(full(d1="clean", cands=["0x10 call 0x40 [call]"]), exp) == "differs"


def test_no_expectation():
    exp = dict(EXP, d1="none")
    exp.pop("d3")
    assert status(full(), exp) == "no expectation"
