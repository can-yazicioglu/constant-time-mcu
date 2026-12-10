# Verification log

One entry per run of `scripts/gate.sh`, appended by the script. Entries are never edited afterwards.

## Gate 0, 2026-12-10 22:59 UTC, PASS
Commit before this run: 5d080fb.

- PASS `g0_sources_marked`: 6 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-10 23:17 UTC, PASS
Commit before this run: f905691.

- PASS `g1_selftest`: 9 checks, failing: none
- PASS `g1_planted_faults`: 12 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 33 passed in 0.33s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-10 23:27 UTC, PASS
Commit before this run: 7dcc2af.

- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, recompute: recompute: PASS (48 values, 2 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 10 checks, failing: none
- PASS `g1_unit_tests`: 33 passed in 0.29s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)
