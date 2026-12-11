#!/usr/bin/env python3
"""The checks that CI runs on every push, with the system clang 18 only.

1. The system clang, the two LLVM libraries it loads, its headers, the linker, the
   disassembler and the Valgrind files are the pinned ones (SHA-256 in
   config/toolchains.json).
2. The self-tests that need no other compiler: the controls on every profile, the IT
   normalisation, the ARMv6-M instruction check, the IT block on Unicorn's Cortex-M0 model,
   the GlobalISel fallback reports, the check for code that D2 cannot decode and the D3
   checks for Memcheck errors of other kinds, for a clean environment and for wrong outputs.
3. A small matrix: every RQ2 function on every profile with clang 18.1.3 at -O2, and the
   x86-64 RQ1 cells of clang 18.1.3 with Valgrind. Each cell is built and run again and
   compared with the committed log.

Usage: .venv/bin/python -I scripts/ci_check.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ctmcu import matrix, selftest, toolchains  # noqa: E402

COMPILER = "ubuntu-clang-18.1.3"
SELFTESTS = ["controls_verdicts", "controls_outputs", "controls_d2", "controls_d3", "it_normalisation_needed",
             "isa_m0plus", "m0_model_runs_it", "globalisel_fallback_seen", "undecodable_code",
             "d3_other_errors", "d3_clean_environment", "d3_wrong_outputs"]
KEYS = ("object_sha256", "objects_sha256", "runtime_sha256", "harness", "d1", "d1_divergence", "insns_min",
        "insns_max", "d2_candidates", "d2_not_executed", "valid", "consistent", "d3", "d3_reports", "d3_report_counts",
        "d3_other_errors", "d3_valgrind", "d3_exit", "d3_output_mismatches", "d3_fatal_signal")


def committed(path):
    return {json.loads(x)["cell_id"]: json.loads(x) for x in (ROOT / path).read_text().splitlines() if x.strip()}


def main():
    ok = True
    files = toolchains.pinned_files([COMPILER])
    bad = toolchains.pin_problems([COMPILER])
    print(f"{'PASS' if not bad else 'FAIL'} system clang, its libraries and headers, linker, disassembler and "
          f"Valgrind: {len(files)} pinned files, not matching the pinned SHA-256: {bad or 'none'}")
    ok &= not bad

    print("self-tests:", ", ".join(SELFTESTS))
    ok &= selftest.main(SELFTESTS) == 0

    rq2 = [s for s in matrix.rq2_specs() if s["compiler"] == COMPILER and s["level"] == "-O2"]
    rq1 = [s for s in matrix.case_specs() if s["compiler"] == COMPILER and s["profile"] == "x86_64"]
    for name, specs, log in (("rq2", rq2, "results/cells.jsonl"), ("rq1", rq1, "results/cases.jsonl")):
        old = committed(log)
        diffs = []
        for spec in specs:
            new = matrix._work(spec)
            ref = old.get(new["cell_id"])
            if ref is None:
                diffs.append(f"{new['cell_id']} not in {log}")
                continue
            diffs += [f"{spec['function']} {spec['profile']} {spec['level']} {spec.get('extra')}: {k} differs"
                      for k in KEYS if new.get(k) != ref.get(k)]
        print(f"{'PASS' if not diffs else 'FAIL'} small matrix {name}: {len(specs)} cells rebuilt and compared "
              f"with {log}, {len(diffs)} differences")
        for d in diffs[:10]:
            print("  ", d)
        ok &= not diffs
    print(f"ci: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
