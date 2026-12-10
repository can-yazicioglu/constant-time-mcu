"""The resumable matrix runner. Writes one JSON line per cell to a results file.

A run stops submitting new cells when its time budget is used up, so that each
foreground step stays short. Running it again continues with the missing cells.
"""
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from . import cell

ROOT = Path(__file__).resolve().parent.parent
SPEC_KEYS = ("function", "profile", "compiler", "level", "variant", "extra")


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
        return _sanitise(cell.run(spec))
    except Exception as exc:  # a failed build or run is recorded, never dropped
        out = dict(spec)
        out.update({"cell_id": cell.cell_id(spec), "valid": False, "d1": "error", "error": repr(exc)[:500]})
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
    Path(path).write_text("\n".join(lines) + "\n")


def run(specs, path, budget_s=480, workers=2):
    done = load(path)
    todo = [s for s in specs if cell.cell_id(s) not in done]
    start = time.time()
    finished = 0
    with ProcessPoolExecutor(max_workers=workers) as pool:
        pending = set()
        it = iter(todo)
        for _ in range(workers * 2):
            s = next(it, None)
            if s is not None:
                pending.add(pool.submit(_work, s))
        while pending:
            for fut in as_completed(list(pending)):
                pending.remove(fut)
                rec = fut.result()
                done[rec["cell_id"]] = rec
                finished += 1
                if time.time() - start < budget_s:
                    s = next(it, None)
                    if s is not None:
                        pending.add(pool.submit(_work, s))
                break
    write_sorted(path, done)
    missing = sum(1 for s in specs if cell.cell_id(s) not in done)
    return finished, missing, round(time.time() - start, 1)


def compare(specs, path_a, path_b, keys=("object_sha256", "d1", "d1_divergence", "insns_min", "insns_max",
                                         "d2_candidates", "valid", "consistent")):
    a, b = load(path_a), load(path_b)
    diffs = []
    for s in specs:
        cid = cell.cell_id(s)
        if cid not in a or cid not in b:
            diffs.append(f"{cid} missing in one run")
            continue
        for k in keys:
            if a[cid].get(k) != b[cid].get(k):
                diffs.append(f"{s['function']} {s['profile']} {s['compiler']} {s['level']}: {k} differs")
    return diffs


if __name__ == "__main__":
    print(os.cpu_count())
