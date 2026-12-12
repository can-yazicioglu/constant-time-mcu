"""The resumable matrix runner. Writes one JSON line per cell to a results file.

A run stops submitting new cells when its time budget is used up, so that each
foreground step stays short. Running it again continues with the missing cells, runs again
the cells that another harness version logged, and drops cells that the matrix no longer
specifies.
"""
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from . import HARNESS_VERSION, cell

ROOT = Path(__file__).resolve().parent.parent
SPEC_KEYS = ("function", "code", "profile", "compiler", "level", "variant", "extra")
KYBER_FN = "pqcrystals_kyber512_ref_poly_frommsg"
CODES = ("kyber-b628ba7", "kyber-9b8d306")
X86_FLAG_SETS = (("-Os",), ("-O1",), ("-O2", "-fno-vectorize"), ("-O3", "-fno-vectorize"), ("-O2",), ("-O3",),
                 ("-Oz",), ("-O3", "-fno-vectorize", "-fno-unroll-loops"), ("-Os", "-fno-vectorize", "-fno-unroll-loops"))


def rq2_specs():
    m = json.loads((ROOT / "config" / "matrix.json").read_text())["rq2"]
    out = []
    for f in m["functions"]:
        for c in m["compilers"]:
            for p in m["profiles"]:
                for lv in m["levels"]:
                    for v in m["variants"]:
                        out.append({"function": f, "profile": p, "compiler": c, "level": lv, "variant": v,
                                    "extra": []})
    return out


def rq3_specs():
    """RQ3 cells: the protection variants of every function that breaks in RQ2. The plain
    cells are the RQ2 cells."""
    m = json.loads((ROOT / "config" / "matrix.json").read_text())["rq3"]
    return [{"function": f, "profile": p, "compiler": c, "level": lv, "variant": v, "extra": []}
            for f in m["functions"] for c in m["compilers"] for p in m["profiles"] for lv in m["levels"]
            for v in m["variants"]]


def case_specs():
    """RQ1 cells, for both the pre-fix and the post-fix code: all four compilers on x86-64
    with each of the nine flag sets of X86_FLAG_SETS, Clang 18 on RV64 with and without
    GlobalISel, and the extension to the four microcontroller profiles. Only the pre-fix code
    is also built on x86-64, at -O3 and -Os, with the S3 flag set (E9 to E11), with that set
    without its x86 cmov option (E12) and with the x86 cmov option and `-fno-vectorize` only
    (E13). Both E12 and E13 keep `-fno-vectorize`, so that the scalar path runs, as in E1."""
    m = json.loads((ROOT / "config" / "matrix.json").read_text())["rq2"]
    out = []

    def add(code, prof, comp, flags):
        out.append({"function": KYBER_FN, "code": code, "profile": prof, "compiler": comp, "level": flags[0],
                    "variant": "plain", "extra": list(flags[1:])})

    for code in CODES:
        for comp in m["compilers"]:
            for flags in X86_FLAG_SETS:
                add(code, "x86_64", comp, flags)
        if code == CODES[0]:
            for comp in m["compilers"]:
                for lv in ("-O3", "-Os"):
                    add(code, "x86_64", comp, (lv,) + cell.GM_X86 + cell.GM_FLAGS)
                    add(code, "x86_64", comp, (lv,) + cell.GM_FLAGS)
                    add(code, "x86_64", comp, (lv,) + cell.GM_X86 + ("-fno-vectorize",))
        for lv in m["levels"]:
            add(code, "rv64", "ubuntu-clang-18.1.3", (lv,))
            add(code, "rv64", "ubuntu-clang-18.1.3", (lv, "-fglobal-isel"))
        for comp in m["compilers"]:
            for prof in m["profiles"]:
                for lv in m["levels"]:
                    add(code, prof, comp, (lv,))
    return out


def sort_key(rec):
    return tuple(json.dumps(rec.get(k), sort_keys=True) for k in SPEC_KEYS)


def _sanitise(rec):
    root = str(ROOT)
    for key in ("flags",):
        if key in rec:
            rec[key] = [a.replace(root, ".") for a in rec[key]]
    if "stderr" in rec:
        rec["stderr"] = rec["stderr"].replace(root, ".")
    return rec


def _work(spec):
    try:
        return _sanitise(cell.run(spec, d3=spec["profile"] == "x86_64"))
    except Exception as exc:  # a failed build or run is recorded, never dropped
        out = dict(spec)
        out.update({"cell_id": cell.cell_id(spec), "harness": HARNESS_VERSION, "valid": False, "d1": "error",
                    "error": repr(exc)[:500]})
        return out


def load(path):
    path = Path(path)
    if not path.exists():
        return {}
    recs = {}
    for line in path.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            recs[r["cell_id"]] = r
    return recs


def write_sorted(path, recs):
    lines = [json.dumps(r, sort_keys=True) for r in sorted(recs.values(), key=sort_key)]
    Path(path).parent.mkdir(parents=True, exist_ok=True)   # private/ does not exist in a fresh clone
    Path(path).write_text("\n".join(lines) + "\n")


def cells_to_run(specs, done):
    """The specified cells that are missing from the log or that another harness version
    logged: those are run again."""
    return [s for s in specs if cell.cell_id(s) not in done or done[cell.cell_id(s)].get("harness") != HARNESS_VERSION]


def cells_to_keep(done, specs):
    """The logged cells that the matrix still specifies, so that a changed matrix leaves no
    stale cell."""
    wanted = {cell.cell_id(s) for s in specs}
    return {cid: r for cid, r in done.items() if cid in wanted}


def run(specs, path, budget_s=480, workers=2, work=None):
    """Run the cells of `specs` that `cells_to_run` names, keep the cells that
    `cells_to_keep` names, and write the log. `work` builds and runs one cell (tests pass
    their own)."""
    work = work or _work
    done = load(path)
    todo = cells_to_run(specs, done)
    start = time.time()
    finished = 0
    with ProcessPoolExecutor(max_workers=workers) as pool:
        pending = set()
        it = iter(todo)
        for _ in range(workers * 2):
            s = next(it, None)
            if s is not None:
                pending.add(pool.submit(work, s))
        while pending:
            for fut in as_completed(list(pending)):
                pending.remove(fut)
                rec = fut.result()
                done[rec["cell_id"]] = rec
                finished += 1
                if time.time() - start < budget_s:
                    s = next(it, None)
                    if s is not None:
                        pending.add(pool.submit(work, s))
                break
    done = cells_to_keep(done, specs)
    write_sorted(path, done)
    missing = len(cells_to_run(specs, done))
    return finished, missing, round(time.time() - start, 1)


# Fields that may differ between two runs of the same cell. There are none: every field of a
# cell, the harness version included, must be the same in two runs.
MAY_DIFFER = ()


_MISSING = object()


def record_differences(a, b):
    """The fields in which two records of the same cell differ. A field that one record
    lacks differs, whatever its value in the other."""
    return sorted(k for k in set(a) | set(b) if k not in MAY_DIFFER and a.get(k, _MISSING) != b.get(k, _MISSING))


def compare(specs, path_a, path_b):
    """Every difference between two logs of the same cells, field by field."""
    a, b = load(path_a), load(path_b)
    diffs = []
    for s in specs:
        cid = cell.cell_id(s)
        if cid not in a or cid not in b:
            diffs.append(f"{cid} missing in one run")
            continue
        for k in record_differences(a[cid], b[cid]):
            diffs.append(f"{s['function']} {s['profile']} {s['compiler']} {s['level']}: {k} differs")
    return diffs



# The log of each matrix, relative to the repository. RQ1 writes to private/ first, and its
# results reach results/ only through release_cases.
LOGS = {"rq2": "results/cells.jsonl", "rq1": "private/cases.jsonl", "rq3": "results/protections.jsonl"}
RQ1_PUBLIC = "results/cases.jsonl"


def specs_of(name):
    """The cells of the matrix `name`."""
    return {"rq2": rq2_specs, "rq1": case_specs, "rq3": rq3_specs}[name]()


def run_set(name, out=None, budget_s=480, root=ROOT, specs=None, work=None, workers=2):
    """`scripts/ctm.py matrix`: run the matrix `name` into its log under `root`, or into
    `out`. The RQ1 results are copied to results/ by `release_cases`, and only when every
    cell has run and no other file was named. Returns the exit status of the command.
    `specs` and `work` stand in for the matrix and the cell work in tests."""
    specs = specs if specs is not None else specs_of(name)
    path = Path(out) if out else Path(root) / LOGS[name]
    finished, missing, secs = run(specs, path, budget_s=budget_s, workers=workers, work=work)
    print(f"matrix {name}: {finished} cells run in {secs} s, {missing} still missing")
    if name == "rq1" and not missing and not out:
        return release_cases(path, Path(root) / RQ1_PUBLIC)
    return 0


def compare_set(name, path_a, path_b, specs=None):
    """`scripts/ctm.py compare`: compare two logs of the matrix `name` in every field and
    print the first differences. Returns 0 when they are identical and 1 otherwise, which
    the gates read."""
    specs = specs if specs is not None else specs_of(name)
    diffs = compare(specs, path_a, path_b)
    for d in diffs[:20]:
        print(d)
    print(f"compare: {'IDENTICAL' if not diffs else 'DIFFERENT'} ({len(specs)} cells, {len(diffs)} differences)")
    return 0 if not diffs else 1


def release_cases(private_path, public_path):
    """Copy the RQ1 results to results/ only if every post-fix cell is clean in D1 and not
    flagged by D3. Otherwise stop: a violation there would be a finding that
    is not in any source, and the results then stay in private/ and are not published."""
    recs = load(private_path)
    current = [r for r in recs.values() if r.get("code") == CODES[1]
               and (r.get("d1") != "clean" or r.get("d3") == "flagged")]
    if current:
        print(f"STOP: {len(current)} post-fix cells are not clean. Results stay in private/.")
        return 3
    write_sorted(public_path, recs)
    print(f"released {len(recs)} RQ1 cells to {public_path}")
    return 0
