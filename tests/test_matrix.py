"""Rules of the matrix runs that no cell shows: the RQ1 results leave private/ only after a
finished run without `--out` in which every post-fix cell is clean in D1 and not flagged by
D3, also as `scripts/ctm.py matrix` runs them, `make matrix` runs again the cells that
another harness version logged and keeps only
the cells that the matrix specifies, and two runs are compared in every field, with the
exit status that the gates read."""
import importlib.util
from functools import partial
from pathlib import Path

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


def _work_as(post_fix, spec):
    # stands in for a cell: clean, with the fields of `post_fix` in a post-fix cell
    rec = dict(spec, cell_id=cell.cell_id(spec), harness=HARNESS_VERSION, d1="clean", d3="clean")
    if spec.get("code") == POST:
        rec.update(post_fix)
    return rec


def test_rq1_reaches_results_only_through_the_release(tmp_path):
    private, public = tmp_path / matrix.LOGS["rq1"], tmp_path / matrix.RQ1_PUBLIC
    assert private.parent.name == "private" and public.parent.name == "results"
    specs = [_spec("-O1", PRE), _spec("-O2"), _spec("-O3")]

    def run(fields, **kw):
        return matrix.run_set("rq1", root=tmp_path, specs=specs, work=partial(_work_as, fields), workers=1, **kw)

    for fields in ({"d1": "violation"}, {"d3": "flagged"}, {"d1": "error"}):
        assert run(fields) == 3
        assert private.exists() and not public.exists()
        private.unlink()
    # an unfinished run, and a run into a named file, are not released
    assert run({}, budget_s=0) == 0
    assert len(matrix.load(private)) == 2 and not public.exists()
    other = tmp_path / "other.jsonl"
    assert run({}, out=other) == 0
    assert other.exists() and not public.exists()
    # a finished run whose post-fix cells are clean is copied to results/
    assert run({}) == 0
    assert len(matrix.load(private)) == 3 and public.read_text() == private.read_text()
    # the other matrices write to results/ directly
    for name in ("rq2", "rq3"):
        assert matrix.run_set(name, root=tmp_path, specs=specs, work=partial(_work_as, {}), workers=1) == 0
        assert (tmp_path / matrix.LOGS[name]).parent.name == "results"
        assert len(matrix.load(tmp_path / matrix.LOGS[name])) == 3


def test_compare_set_gives_the_exit_status(tmp_path, capsys):
    specs = [_spec("-O1"), _spec("-O2")]
    a, b = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    recs = {cell.cell_id(s): _rec(s) for s in specs}
    matrix.write_sorted(a, recs)
    matrix.write_sorted(b, recs)
    assert matrix.compare_set("rq1", a, b, specs=specs) == 0
    assert capsys.readouterr().out.endswith("compare: IDENTICAL (2 cells, 0 differences)\n")
    recs[cell.cell_id(specs[0])]["d3"] = "flagged"
    matrix.write_sorted(b, recs)
    assert matrix.compare_set("rq1", a, b, specs=specs) == 1
    assert capsys.readouterr().out.endswith("compare: DIFFERENT (2 cells, 1 differences)\n")


def test_the_command_line_hands_the_matrices_to_matrix(monkeypatch):
    spec = importlib.util.spec_from_file_location("ctm", Path(__file__).resolve().parent.parent / "scripts" / "ctm.py")
    ctm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ctm)
    calls = []
    monkeypatch.setattr(matrix, "run_set", lambda name, out=None, budget_s=480: calls.append((name, out, budget_s)) or 3)
    monkeypatch.setattr(matrix, "compare_set", lambda name, a, b: calls.append((name, a, b)) or 1)
    assert ctm.main(["matrix", "rq1"]) == 3
    assert ctm.main(["matrix", "rq3", "--budget", "10", "--out", "x.jsonl"]) == 3
    assert ctm.main(["compare", "rq2", "a.jsonl", "b.jsonl"]) == 1
    assert ctm.main(["matrix", "rq4"]) == 2 and ctm.main(["compare", "rq2", "a.jsonl"]) == 2
    assert calls == [("rq1", None, 480.0), ("rq3", "x.jsonl", 10.0), ("rq2", "a.jsonl", "b.jsonl")]


def test_cells_to_run_and_cells_to_keep():
    current, old, missing = _spec("-O1"), _spec("-O2"), _spec("-O3")
    gone = _spec("-Os")                  # no longer in the matrix
    done = {cell.cell_id(current): _rec(current), cell.cell_id(gone): _rec(gone)}
    done[cell.cell_id(old)] = dict(_rec(old), harness="0.0.0")
    specs = [current, old, missing]
    assert matrix.cells_to_run(specs, done) == [old, missing]
    assert set(matrix.cells_to_keep(done, specs)) == {cell.cell_id(current), cell.cell_id(old)}


def _fake_work(spec):
    # stands in for building and running a cell
    return dict(spec, cell_id=cell.cell_id(spec), harness=HARNESS_VERSION, d1="clean", ran=True)


def test_run_reruns_old_cells_and_drops_unspecified_ones(tmp_path):
    current, old, missing, gone = _spec("-O1"), _spec("-O2"), _spec("-O3"), _spec("-Os")
    log = tmp_path / "log.jsonl"
    recs = [_rec(current), dict(_rec(old), harness="0.0.0"), _rec(gone)]
    matrix.write_sorted(log, {r["cell_id"]: r for r in recs})
    finished, still_missing, _ = matrix.run([current, old, missing], log, workers=1, work=_fake_work)
    after = matrix.load(log)
    assert (finished, still_missing) == (2, 0)
    assert set(after) == {cell.cell_id(s) for s in (current, old, missing)}
    assert "ran" not in after[cell.cell_id(current)]
    assert after[cell.cell_id(old)]["ran"] and after[cell.cell_id(missing)]["ran"]


def test_compare_reads_every_field(tmp_path):
    specs = [_spec("-O1"), _spec("-O2")]
    a, b = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    recs = {cell.cell_id(s): dict(_rec(s), d2_predicated=3, d1_runs=27) for s in specs}
    matrix.write_sorted(a, recs)
    matrix.write_sorted(b, recs)
    assert matrix.compare(specs, a, b) == []
    for field, value in (("d2_predicated", 2), ("d1_runs", 28), ("code_size_object", 40)):
        changed = {cid: dict(r) for cid, r in recs.items()}
        changed[cell.cell_id(specs[1])][field] = value
        matrix.write_sorted(b, changed)
        assert matrix.compare(specs, a, b) == [f"{specs[1]['function']} x86_64 llvm-15.0.6 -O2: {field} differs"]
    matrix.write_sorted(b, {cell.cell_id(specs[0]): recs[cell.cell_id(specs[0])]})
    assert matrix.compare(specs, a, b) == [f"{cell.cell_id(specs[1])} missing in one run"]


def test_two_runs_must_agree_in_every_field():
    # no field of a cell may differ between two runs, and every field of a logged record is read,
    # also the D3 fields of an x86-64 cell and a field that one of the two records lacks
    import json
    from pathlib import Path
    assert matrix.MAY_DIFFER == ()
    log = Path(__file__).resolve().parent.parent / "results" / "cases.jsonl"
    recs = [json.loads(line) for line in log.read_text().splitlines() if line.strip()]
    x86 = next(r for r in recs if r["profile"] == "x86_64" and "d3" in r)
    for rec in (recs[0], x86):
        for key in rec:
            other = dict(rec, **{key: "changed"})
            assert matrix.record_differences(rec, other) == [key]
            fewer = {k: v for k, v in rec.items() if k != key}
            assert matrix.record_differences(rec, fewer) == [key]
            assert matrix.record_differences(fewer, rec) == [key]
