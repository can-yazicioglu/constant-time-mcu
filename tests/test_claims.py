"""Tests of scripts/recompute.py: the marker check and the counts of the RQ2 cells."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("recompute", ROOT / "scripts" / "recompute.py")
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)


def _check(tmp_path, text, values):
    page = tmp_path / "page.md"
    page.write_text(text)
    return rc.check_claims(values, [page])


def test_marker_with_capitals_is_checked(tmp_path):
    assert _check(tmp_path, "<!--c:rq1_cells_E13-->8<!--/c-->", {"rq1_cells_E13": 8}) == []
    assert _check(tmp_path, "<!--c:rq1_cells_E13-->5<!--/c-->", {"rq1_cells_E13": 8})


def test_unknown_key_fails(tmp_path):
    assert _check(tmp_path, "<!--c:no_such_key-->1<!--/c-->", {})


def test_malformed_marker_fails(tmp_path):
    assert _check(tmp_path, "value <!--c:key with space-->1<!--/c-->", {"key": 1})
    assert _check(tmp_path, "<!--c:key-->1 and no closing comment", {"key": 1})


def test_mistyped_markers_fail(tmp_path):
    assert _check(tmp_path, "<!-- c:key-->1<!--/c-->", {"key": 1})
    assert _check(tmp_path, "<!--C:key-->1<!--/c-->", {"key": 1})
    assert _check(tmp_path, "1<!--/c-->", {})


def test_value_shown_as_code(tmp_path):
    assert _check(tmp_path, "<!--c:key-->`ct_eq`<!--/c-->", {"key": "ct_eq"}) == []


def test_rq2_counts_invalid_and_inconsistent_cells_apart():
    # only plain cells without extra flags count, and invalid cells and cells in which D1 and
    # D2 disagree count apart
    m = rc.MATRIX["rq2"]
    f, p, c, lv = m["functions"][0], m["profiles"][0], m["compilers"][0], m["levels"]

    def r(level, **kw):
        return dict({"function": f, "profile": p, "compiler": c, "level": level, "variant": "plain", "extra": [],
                     "valid": True, "consistent": True, "d1": "clean"}, **kw)
    s = rc.rq2([r(lv[0], valid=False), r(lv[1], valid=False, d1="violation"), r(lv[2], consistent=False),
                r(lv[3], variant="asm_barrier", consistent=False), r(lv[4], extra=["-x"], valid=False)])
    v = rc.claims_rq2(s)
    assert (s["cells"], s["violations"], v["rq2_invalid"], v["rq2_inconsistent"]) == (3, 1, 2, 1)


def test_rq2_compilers_that_affect_the_most_and_the_fewest_functions():
    # on each profile, the compilers with the most and the fewest functions that have a
    # violating level, by name and with ties joined, not those with the most or the fewest
    # violating cells
    from collections import defaultdict
    m = rc.MATRIX["rq2"]
    f, (p0, p1), c = m["functions"], m["profiles"][:2], m["compilers"]
    grid = defaultdict(int)
    # on p0 the first compiler has the most cells (5), in one function, the second the most
    # functions (3), with 3 cells, the third the fewest cells (2), in 2 functions, and the
    # fourth 4 cells in 2 functions
    for fn, comp, levels in ((f[0], c[0], 5), (f[0], c[1], 1), (f[1], c[1], 1), (f[2], c[1], 1), (f[0], c[2], 1),
                             (f[1], c[2], 1), (f[0], c[3], 2), (f[1], c[3], 2)):
        grid[(fn, p0, comp)] = levels
    # on p1 the first two compilers tie with 2 functions, and the other two with none
    for fn, comp in ((f[0], c[0]), (f[1], c[0]), (f[2], c[1]), (f[3], c[1])):
        grid[(fn, p1, comp)] = 1
    v = rc.claims_rq2({"cells": 0, "violations": 0, "invalid": [], "inconsistent": [], "grid": grid})
    label = rc.COMPILER_LABEL
    assert (v[f"rq2_most_{p0}"], v[f"rq2_fewest_{p0}"]) == (label[c[1]], label[c[0]])
    assert (v[f"rq2_most_{p1}"], v[f"rq2_fewest_{p1}"]) == (f"{label[c[0]]} and {label[c[1]]}",
                                                            f"{label[c[2]]} and {label[c[3]]}")
