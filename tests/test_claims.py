"""Tests of scripts/recompute.py: the marker check, the counts of the RQ2 cells, also per function,
profile and compiler and per profile and level, the tables of
the RQ2 page and the whole page of a small matrix (tests/golden/rq2.txt), its section on IT
blocks, every cell of the heat map and the check that make check runs."""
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
    # each mistyped part alone, so that the rule of the other part cannot make it fail
    for text in ("<!--C:key-->1", "<!-- c:key-->1", "1<!-- /c -->", "1<!--/C-->"):
        assert _check(tmp_path, text, {"key": 1}), text


def test_value_shown_as_code(tmp_path):
    assert _check(tmp_path, "<!--c:key-->`ct_eq`<!--/c-->", {"key": "ct_eq"}) == []


def test_rq2_counts_invalid_and_inconsistent_cells_apart():
    # only plain cells without extra flags count, and invalid cells and cells in which D1 and
    # D2 disagree count apart, an invalid cell in which they disagree in both
    m = rc.MATRIX["rq2"]
    f, p, c, lv = m["functions"][0], m["profiles"][0], m["compilers"][0], m["levels"]

    def r(level, **kw):
        return dict({"function": f, "profile": p, "compiler": c, "level": level, "variant": "plain", "extra": [],
                     "valid": True, "consistent": True, "d1": "clean"}, **kw)
    s = rc.rq2([r(lv[0], valid=False), r(lv[1], valid=False, d1="violation", consistent=False), r(lv[2], consistent=False),
                r(lv[3], variant="asm_barrier", consistent=False), r(lv[4], extra=["-x"], valid=False)])
    v = rc.claims_rq2(s)
    assert (s["cells"], s["violations"], v["rq2_invalid"], v["rq2_inconsistent"]) == (3, 1, 2, 2)


def test_rq2_counts_violating_levels_per_function_and_cells_per_level():
    # the grid counts the violating levels of each function, profile and compiler (the heat
    # map and the rows), by_level the violating cells of each profile and level (the RQ2
    # page). A clean cell and a cell that D1 could not run count in neither, a violation in
    # an invalid cell counts, and a variant cell or a cell with extra flags is no RQ2 cell
    m = rc.MATRIX["rq2"]
    f, p, c, lv = m["functions"], m["profiles"], m["compilers"], m["levels"]

    def r(fn, prof, comp, level, **kw):
        return dict({"function": fn, "profile": prof, "compiler": comp, "level": level, "variant": "plain",
                     "extra": [], "valid": True, "consistent": True, "d1": "clean"}, **kw)
    s = rc.rq2([r(f[0], p[0], c[0], lv[0], d1="violation"), r(f[0], p[0], c[0], lv[1], d1="violation"),
                r(f[0], p[0], c[0], lv[2]), r(f[1], p[0], c[1], lv[0], d1="violation"),
                r(f[1], p[1], c[0], lv[3], d1="violation", valid=False), r(f[2], p[2], c[2], lv[4], d1="error"),
                r(f[2], p[3], c[3], lv[4], d1="violation", variant="asm_barrier"),
                r(f[3], p[3], c[3], lv[4], d1="violation", extra=["-fno-unroll-loops"])])
    assert dict(s["grid"]) == {(f[0], p[0], c[0]): 2, (f[1], p[0], c[1]): 1, (f[1], p[1], c[0]): 1}
    assert dict(s["by_level"]) == {(p[0], lv[0]): 2, (p[0], lv[1]): 1, (p[1], lv[3]): 1}
    assert (s["cells"], s["violations"], len(s["invalid"])) == (6, 4, 1)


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


def test_rq2_rows_follow_the_compiler_order_and_never_means_no_profile():
    # a row gives the violating levels of a function on a profile per compiler, in the order
    # of the tables, clang 15.0.6, 17.0.6, 18.1.3 and 23.1.7, written out here. A function
    # counts as never branching only when no profile has a violating level, the Cortex-M4
    # and the Cortex-M33 included
    from collections import defaultdict
    m = rc.MATRIX["rq2"]
    order = ["llvm-15.0.6", "llvm-17.0.6", "ubuntu-clang-18.1.3", "llvm-23.1.7"]
    assert sorted(m["compilers"]) == sorted(order)
    f = m["functions"]
    grid = defaultdict(int)
    for i, comp in enumerate(order):
        grid[(f[0], "m0plus", comp)] = i + 1
    grid[(f[1], "m4", order[2])] = 1
    grid[(f[2], "m33", order[0])] = 2
    v = rc.claims_rq2({"cells": 0, "violations": 0, "invalid": [], "inconsistent": [], "grid": grid})
    assert [v[f"rq2_row_{f[0]}_m0plus"], v[f"rq2_row_{f[1]}_m4"], v[f"rq2_row_{f[2]}_m33"]] == ["1 2 3 4", "0 0 1 0", "2 0 0 0"]
    assert [v[f"rq2_any_{fn}"] for fn in f[:4]] == [1, 1, 1, 0]
    assert [v[f"rq2_violations_{p}"] for p in ("m0plus", "m4", "m33", "rv32imc")] == [10, 1, 2, 0]
    assert (v["rq2_functions_never"], v["rq2_functions_some"]) == (len(f) - 3, 3)



def test_make_check_covers_the_four_generated_files_and_every_page(tmp_path, monkeypatch):
    # the generated files are the three results pages and the heat map, written out here,
    # and the marker check reads the README and every page of docs/ when no files are given
    _, files, _ = rc.outputs()
    assert sorted(str(p.relative_to(ROOT)) for p in files) == [
        "docs/figures/rq2_heatmap.svg", "docs/results/rq1.md", "docs/results/rq2.md", "docs/results/rq3.md"]
    (tmp_path / "docs").mkdir()
    (tmp_path / "README.md").write_text("<!--c:key-->2<!--/c-->\n")
    (tmp_path / "docs" / "x.md").write_text("<!--c:key-->3<!--/c-->\n")
    monkeypatch.setattr(rc, "ROOT", tmp_path)
    assert [p.split(":")[0] for p in rc.check_claims({"key": 1})] == ["README.md", "x.md"]


def test_make_check_fails_on_each_generated_file_and_each_page(tmp_path, monkeypatch, capsys):
    # main(["--check"]), which make check runs, compares every generated file with the one
    # on disk and checks the markers of the README and of every page of docs/, here also pages
    # whose names sort before and after those of the repository: each file that differs or is
    # missing and each page with a wrong value fails the check alone and is named, and a
    # missing cell fails it too. Without --check, main writes every file
    names = ["docs/figures/rq2_heatmap.svg", "docs/results/rq1.md", "docs/results/rq2.md", "docs/results/rq3.md"]
    pages = ["README.md"] + [f"docs/{n}.md" for n in ("aaa", "background", "claims", "primer", "review", "sources",
                                                      "zzz")]
    files = {tmp_path / n: f"{n}\n" for n in names}
    missing = []
    monkeypatch.setattr(rc, "ROOT", tmp_path)
    monkeypatch.setattr(rc, "outputs", lambda: ({"missing": list(missing)}, dict(files), {"key": 1}))

    def write(wrong=None, gone=None):
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content + ("changed\n" if path == wrong else ""))
            if path == gone:
                path.unlink()
        for page in pages:
            (tmp_path / page).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / page).write_text(f"<!--c:key-->{2 if page == wrong else 1}<!--/c-->\n")

    def check():
        status = rc.main(["--check"])
        return status, capsys.readouterr().out
    write()
    status, out = check()
    assert status == 0 and "recompute: PASS" in out
    for path in files:
        for change in ({"wrong": path}, {"gone": path}):
            write(**change)
            status, out = check()
            assert status == 1 and f"{path.relative_to(tmp_path)} differs from the log" in out, change
    for page in pages:
        write(wrong=page)
        status, out = check()
        assert status == 1 and f"{Path(page).name}: claim key shows 2" in out, page
    write()
    missing.append(("f", "p", "c", "-O1"))
    assert check()[0] == 1
    missing.clear()
    for path in files:
        path.unlink()
    assert rc.main([]) == 0 and all(path.read_text() == content for path, content in files.items())


def test_the_heat_map_shows_the_compiler_that_its_title_and_the_readme_name():
    # the heat map draws the cells of the compiler that its title names, make check draws it
    # for HEATMAP_COMPILER, whose name the key rq2_heatmap_compiler gives to the marker of
    # the README, and the image of the README names the same compiler
    from collections import defaultdict
    m = rc.MATRIX["rq2"]
    f, p = m["functions"][0], m["profiles"][0]
    grid = defaultdict(int)
    for i, comp in enumerate(m["compilers"]):
        grid[(f, p, comp)] = i + 1
    for i, comp in enumerate(m["compilers"]):
        svg = rc.heatmap_svg({"grid": grid}, comp)
        assert f"{rc.COMPILER_LABEL[comp]}</text>" in svg, comp
        assert f"<title>{f}, {rc.PROFILE_LABEL[p]}: {i + 1} of 5 levels</title>" in svg, comp
    _, files, values = rc.outputs()
    s = rc.rq2(rc.load(rc.CELLS))
    assert files[ROOT / "docs" / "figures" / "rq2_heatmap.svg"] == rc.heatmap_svg(s, rc.HEATMAP_COMPILER)
    assert values["rq2_heatmap_compiler"] == rc.COMPILER_LABEL[rc.HEATMAP_COMPILER]
    image = [line for line in (ROOT / "README.md").read_text().splitlines() if "rq2_heatmap.svg" in line]
    assert len(image) == 1 and values["rq2_heatmap_compiler"] in image[0]


def test_the_heat_map_draws_each_count_in_its_cell():
    # every cell of the heat map shows the count of its own function, profile and compiler:
    # its title names them, its number and its colour give the count, and its number and its
    # coloured box stand in the column of its profile and the row of its function. The counts
    # differ between the profiles of a function and between neighbouring functions
    import re
    from collections import defaultdict
    m = rc.MATRIX["rq2"]
    fns, profs, comps = m["functions"], m["profiles"], m["compilers"]
    grid = defaultdict(int)
    for i, f in enumerate(fns):
        for j, p in enumerate(profs):
            for k, c in enumerate(comps):
                grid[(f, p, c)] = (i + j + k) % 6
    label = {rc.PROFILE_LABEL[p]: p for p in profs}
    cell = re.compile(r'<g><title>([^,<]+), ([^:<]+): (\d) of 5 levels</title><rect x="([\d.]+)" y="([\d.]+)" '
                      r'width="([\d.]+)" height="([\d.]+)" rx="2" fill="(#[0-9a-f]+)"/><text x="([\d.]+)" y="([\d.]+)" '
                      r'text-anchor="middle" fill="#[0-9a-f]+">(\d)</text></g>')
    for comp in comps:
        svg = rc.heatmap_svg({"grid": grid}, comp)
        column = {name: x for x, name in re.findall(r'<text x="([\d.]+)" y="[\d.]+" text-anchor="middle" '
                                                     r'fill="#1a1a1a">([^<]+)</text>', svg) if name in label}
        row = {name: y for y, name in re.findall(r'<text x="[\d.]+" y="([\d.]+)" text-anchor="end" '
                                                  r'fill="#1a1a1a">([^<]+)</text>', svg)}
        assert sorted(column) == sorted(label) and sorted(row) == sorted(fns), comp
        seen = []
        for f, name, n, rx, ry, width, height, fill, x, y, shown in cell.findall(svg):
            p = label[name]
            want = grid[(f, p, comp)]
            assert (int(n), int(shown)) == (want, want), (comp, f, p)
            assert fill == (rc.ZERO_FILL if want == 0 else rc.RAMP[want - 1]), (comp, f, p)
            assert (x, y) == (column[name], row[f]), (comp, f, p)
            # the coloured box is centred on the number, 4 pixels above its baseline
            assert (float(rx) + float(width) / 2, float(ry) + float(height) / 2 + 4) == (float(x), float(y)), (comp, f, p)
            seen.append((f, p))
        assert sorted(seen) == sorted((f, p) for f in fns for p in profs), comp


def test_rq2_page_gives_levels_per_function_and_cells_per_level():
    # docs/results/rq2.md gives the functions with a violating level per profile and
    # compiler, the violating levels per function, profile and compiler, and the violating
    # cells per profile and level, each in its own table
    from collections import defaultdict
    m = rc.MATRIX["rq2"]
    fs, ps, cs, lvs = m["functions"], m["profiles"], m["compilers"], m["levels"]
    grid, by_level = defaultdict(int), defaultdict(int)
    for i, f in enumerate(fs):
        for j, p in enumerate(ps):
            for k, c in enumerate(cs):
                grid[(f, p, c)] = (i + 2 * j + 3 * k) % 6
    for j, p in enumerate(ps):
        for k, lv in enumerate(lvs):
            by_level[(p, lv)] = 10 * j + k + 1
    page = rc.table_md({"cells": 0, "violations": 0, "invalid": [], "inconsistent": [], "missing": [], "grid": grid,
                        "by_level": by_level})
    head, rest = page.split("## Violating optimisation levels (0 to 5) per function", 1)
    levels, cells = rest.split("## Violating cells per optimisation level", 1)
    for p in ps:
        row = " | ".join(f"{sum(1 for f in fs if grid[(f, p, c)])} of {len(fs)}" for c in cs)
        assert f"| {rc.PROFILE_LABEL[p]} | {row} |" in head.splitlines(), p
        row = " | ".join(str(by_level[(p, lv)]) for lv in lvs)
        assert f"| {rc.PROFILE_LABEL[p]} | {row} |" in cells.splitlines(), p
    for f in fs:
        row = " | ".join(" ".join(str(grid[(f, p, c)]) for c in cs) for p in ps)
        assert f"| `{f}` | {row} |" in levels.splitlines(), f


def test_rq2_page_of_a_small_matrix(monkeypatch):
    # the whole page for a matrix of two functions, profiles, compilers and levels, with
    # stand-in counts in which neighbouring values differ, is the text in tests/golden/rq2.txt,
    # which was checked by reading: the counts of the header, the functions per profile and
    # compiler, the levels per function and the cells per level, each in its row and column
    from collections import Counter
    m = {"functions": ["ct_one", "ct_two"], "profiles": ["m0plus", "m4"], "compilers": ["llvm-15.0.6", "llvm-23.1.7"],
         "levels": ["-O1", "-O2"]}
    counts = {("ct_one", "m0plus"): (1, 2), ("ct_one", "m4"): (0, 3), ("ct_two", "m0plus"): (4, 0),
              ("ct_two", "m4"): (5, 1)}
    grid = Counter({(f, p, c): n for (f, p), ns in counts.items() for c, n in zip(m["compilers"], ns)})
    by_level = Counter({("m0plus", "-O1"): 11, ("m0plus", "-O2"): 12, ("m4", "-O1"): 13, ("m4", "-O2"): 14})
    s = {"cells": 1000, "violations": 37, "invalid": [0] * 3, "inconsistent": [0] * 5, "missing": [0] * 7,
         "grid": grid, "by_level": by_level}
    monkeypatch.setattr(rc, "MATRIX", {"rq2": m})
    assert rc.table_md(s) == (ROOT / "tests" / "golden" / "rq2.txt").read_text()


def test_rq2_page_ends_with_the_it_blocks_where_the_m0plus_branches(monkeypatch):
    # make check appends to docs/results/rq2.md the IT-block cells of the Cortex-M4 and the
    # Cortex-M33 where the Cortex-M0+ branches, each count from its own key
    import sys
    import types
    stub = types.SimpleNamespace(outputs=lambda root: ({}, {"rq2_it_where_m0plus_branches_m4": 11,
                                                             "rq2_it_where_m0plus_branches_m33": 12,
                                                             "rq2_violations_m0plus": 13}))
    monkeypatch.setitem(sys.modules, "recompute_more", stub)
    _, files, _ = rc.outputs()
    assert files[ROOT / "docs" / "results" / "rq2.md"].endswith(
        "\n## IT blocks where the Cortex-M0+ branches\n\nOf the Cortex-M0+ cells with a violation, the number whose cell "
        "for the same function, compiler and level uses IT-block instructions (field `d2_predicated`): Cortex-M4 11, "
        "Cortex-M33 12, of 13.\n")

