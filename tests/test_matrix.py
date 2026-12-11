"""Rules of the matrix runs that no cell shows: the RQ1 results leave private/ only when the
post-fix code is clean in D1 and in D3, and `make matrix` runs again the cells that another
harness version logged and keeps only the cells that the matrix specifies."""
from ctmcu import HARNESS_VERSION, cell, matrix

PRE, POST = matrix.CODES


def _spec(level, code=POST):
    return {"function": "pqcrystals_kyber512_ref_poly_frommsg", "profile": "x86_64", "compiler": "llvm-15.0.6",
            "level": level, "variant": "plain", "code": code, "extra": []}


def _rec(spec, **kw):
    return dict(spec, cell_id=cell.cell_id(spec), harness=HARNESS_VERSION, d1="clean", d3="clean", **kw)


def test_release_copies_clean_post_fix_results(tmp_path):
    private, public = tmp_path / "private.jsonl", tmp_path / "public.jsonl"
    recs = [_rec(_spec("-O1", PRE)), _rec(_spec("-O2"))]
    recs[0]["d1"] = "violation"          # the known case before the fix is published
    matrix.write_sorted(private, {r["cell_id"]: r for r in recs})
    assert matrix.release_cases(private, public) == 0
    assert public.read_text() == private.read_text()


def test_release_stops_on_a_post_fix_violation(tmp_path):
    private, public = tmp_path / "private.jsonl", tmp_path / "public.jsonl"
    for change in ({"d1": "violation"}, {"d3": "flagged"}, {"d1": "error"}):
        rec = _rec(_spec("-O2"))
        rec.update(change)
        matrix.write_sorted(private, {rec["cell_id"]: rec})
        assert matrix.release_cases(private, public) == 3
        assert not public.exists()


def test_cells_to_run_and_cells_to_keep():
    current, old, missing = _spec("-O1"), _spec("-O2"), _spec("-O3")
    gone = _spec("-Os")                  # no longer in the matrix
    done = {cell.cell_id(current): _rec(current), cell.cell_id(gone): _rec(gone)}
    done[cell.cell_id(old)] = dict(_rec(old), harness="0.0.0")
    specs = [current, old, missing]
    assert matrix.cells_to_run(specs, done) == [old, missing]
    assert set(matrix.cells_to_keep(done, specs)) == {cell.cell_id(current), cell.cell_id(old)}
