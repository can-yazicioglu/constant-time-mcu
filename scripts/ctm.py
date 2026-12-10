#!/usr/bin/env python3
"""Command-line entry point. Puts the repository on the import path and dispatches.

Usage:
  python3 -I scripts/ctm.py selftest [CHECK ...]
  python3 -I scripts/ctm.py matrix rq2|rq1 [--budget SECONDS] [--out FILE]
  python3 -I scripts/ctm.py compare rq2|rq1 FILE_A FILE_B

rq2 results go to results/cells.jsonl. rq1 results go to private/cases.jsonl first and
are copied to results/ only if no cell of the post-fix library code shows a violation.
With --out, rq1 results stay in the given file and nothing is copied.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    command, rest = argv[0], argv[1:]
    if command == "selftest":
        from ctmcu import selftest
        return selftest.main(rest)
    if command in ("matrix", "compare"):
        from ctmcu import matrix
        if not rest or rest[0] not in ("rq2", "rq1"):
            print("known sets: rq2, rq1")
            return 2
        specs = matrix.rq2_specs() if rest[0] == "rq2" else matrix.case_specs()
        if command == "compare":
            diffs = matrix.compare(specs, rest[1], rest[2])
            for d in diffs[:20]:
                print(d)
            print(f"compare: {'IDENTICAL' if not diffs else 'DIFFERENT'} ({len(specs)} cells, {len(diffs)} differences)")
            return 0 if not diffs else 1
        budget = float(rest[rest.index("--budget") + 1]) if "--budget" in rest else 480
        default = ROOT / "results" / "cells.jsonl" if rest[0] == "rq2" else ROOT / "private" / "cases.jsonl"
        out = rest[rest.index("--out") + 1] if "--out" in rest else str(default)
        finished, missing, secs = matrix.run(specs, out, budget_s=budget)
        print(f"matrix {rest[0]}: {finished} cells run in {secs} s, {missing} still missing")
        if rest[0] == "rq1" and not missing and "--out" not in rest:
            return matrix.release_cases(out, ROOT / "results" / "cases.jsonl")
        return 0
    print(f"unknown command {command}")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
