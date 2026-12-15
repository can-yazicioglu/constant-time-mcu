# Verification log

One entry per run of `scripts/gate.sh`, appended by the script, and one entry for the publication on 14 Dec 2026. Entries are not edited afterwards, apart from the commit hashes that the publication mapped to the rewritten commits (R3-12) and two sentences of the entry of the publication, which rounds 27 and 28 made more exact (R27-9, R28-11).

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
Commit before this run: 6b60ed9.

- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, recompute: recompute: PASS (48 values, 2 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 10 checks, failing: none
- PASS `g1_unit_tests`: 33 passed in 0.29s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-10 23:47 UTC, PASS
Commit before this run: b285e2a.

- PASS `g3_cases_complete_and_valid`: 252 of 252 cells, invalid or with wrong outputs: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, GlobalISel fallbacks: 0
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, differs: none, without expectation: E8
- PASS `g3_d1_d3_agree`: 72 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (252 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, recompute: recompute: PASS (78 values, 3 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 10 checks, failing: none
- PASS `g1_planted_faults`: 13 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 40 passed in 0.31s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 00:05 UTC, PASS
Commit before this run: 7980a40.

- PASS `g4_protections_complete_and_valid`: 3200 of 3200 cells, invalid, inconsistent or with unexpected flags: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (3200 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 260 of 260 cells, invalid or with wrong outputs: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, GlobalISel fallbacks: 0
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10
- PASS `g3_d1_d3_agree`: 80 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (260 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, recompute: recompute: PASS (199 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 10 checks, failing: none
- PASS `g1_planted_faults`: 13 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 42 passed in 0.34s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 00:21 UTC, FAIL
Commit before this run: da2734f.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 77 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g6_forbidden_words`: hits: none
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, recompute: recompute: PASS (259 values, 4 files)
- PASS `g1_unit_tests`: 42 passed in 0.35s
- PASS `g1_lint`: All checks passed!
- FAIL `g1_prose`: prose check: FAIL (2 problems)

## Gate 6, 2026-12-11 00:22 UTC, PASS
Commit before this run: 5b69356.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 77 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g6_forbidden_words`: hits: none
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, recompute: recompute: PASS (259 values, 4 files)
- PASS `g1_unit_tests`: 43 passed in 0.40s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 01:54 UTC, PASS
Commit before this run: 78434b9. The working tree matched that commit.

- PASS `g0_sources_marked`: 12 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 8 pinned binaries, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 01:56 UTC, PASS
Commit before this run: 78434b9. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 12 checks, failing: none
- PASS `g1_planted_faults`: 17 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 52 passed in 0.48s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 01:58 UTC, PASS
Commit before this run: 78434b9. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, recompute: recompute: PASS (339 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 12 checks, failing: none
- PASS `g1_unit_tests`: 52 passed in 0.57s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 02:01 UTC, PASS
Commit before this run: 78434b9. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, recompute: recompute: PASS (339 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 12 checks, failing: none
- PASS `g1_planted_faults`: 17 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 52 passed in 0.60s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 02:11 UTC, PASS
Commit before this run: 78434b9. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 3200 of 3200 cells, invalid, inconsistent or with unexpected flags: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (3200 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, recompute: recompute: PASS (339 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 12 checks, failing: none
- PASS `g1_planted_faults`: 17 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 52 passed in 0.47s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 02:12 UTC, PASS
Commit before this run: 78434b9. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 85 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, recompute: recompute: PASS (339 values, 4 files)
- PASS `g1_unit_tests`: 52 passed in 0.51s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 03:17 UTC, PASS
Commit before this run: 447df2b. The working tree matched that commit.

- PASS `g0_sources_marked`: 14 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 15 pinned binaries, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 03:18 UTC, PASS
Commit before this run: 447df2b. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 13 checks, failing: none
- PASS `g1_planted_faults`: 18 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 54 passed in 0.49s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 03:20 UTC, PASS
Commit before this run: 447df2b. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (463 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 13 checks, failing: none
- PASS `g1_unit_tests`: 54 passed in 0.59s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 03:23 UTC, PASS
Commit before this run: 447df2b. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (463 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 13 checks, failing: none
- PASS `g1_planted_faults`: 18 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 54 passed in 0.51s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 03:34 UTC, PASS
Commit before this run: 447df2b. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, invalid, inconsistent or with unexpected flags: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (463 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 13 checks, failing: none
- PASS `g1_planted_faults`: 18 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 54 passed in 0.55s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 03:35 UTC, PASS
Commit before this run: 447df2b. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 95 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (463 values, 4 files)
- PASS `g1_unit_tests`: 54 passed in 0.54s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 03:41 UTC, PASS
Commit before this run: 078a02d. The working tree matched that commit.

- PASS `g0_sources_marked`: 14 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 15 pinned binaries, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 03:42 UTC, PASS
Commit before this run: 3f63281. The working tree matched that commit.

- PASS `g0_sources_marked`: 14 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 15 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 04:22 UTC, PASS
Commit before this run: f48da6e. The working tree matched that commit.

- PASS `g0_sources_marked`: 15 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 04:23 UTC, PASS
Commit before this run: f48da6e. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 14 checks, failing: none
- PASS `g1_planted_faults`: 19 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 57 passed in 0.44s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 04:25 UTC, PASS
Commit before this run: f48da6e. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (463 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 14 checks, failing: none
- PASS `g1_unit_tests`: 57 passed in 0.50s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 04:29 UTC, PASS
Commit before this run: f48da6e. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (463 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 14 checks, failing: none
- PASS `g1_planted_faults`: 19 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 57 passed in 0.52s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 04:39 UTC, PASS
Commit before this run: f48da6e. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, invalid, inconsistent or with unexpected flags: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (463 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 14 checks, failing: none
- PASS `g1_planted_faults`: 19 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 57 passed in 0.46s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 04:40 UTC, PASS
Commit before this run: f48da6e. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 100 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (463 values, 4 files)
- PASS `g1_unit_tests`: 57 passed in 0.53s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 05:30 UTC, PASS
Commit before this run: d1d6ff0. The working tree matched that commit.

- PASS `g0_sources_marked`: 16 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 05:31 UTC, PASS
Commit before this run: d1d6ff0. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 14 checks, failing: none
- PASS `g1_planted_faults`: 20 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 60 passed in 0.47s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 05:34 UTC, PASS
Commit before this run: d1d6ff0. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (466 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 14 checks, failing: none
- PASS `g1_unit_tests`: 60 passed in 0.47s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 05:37 UTC, PASS
Commit before this run: d1d6ff0. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (466 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 14 checks, failing: none
- PASS `g1_planted_faults`: 20 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 60 passed in 0.47s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 05:48 UTC, PASS
Commit before this run: d1d6ff0. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, invalid, inconsistent or with unexpected flags: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (466 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 14 checks, failing: none
- PASS `g1_planted_faults`: 20 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 60 passed in 0.48s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 05:49 UTC, FAIL
Commit before this run: d1d6ff0. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- FAIL `g6_claims_table_covers_markers`: 103 README claim keys, not named in docs/claims.md: ['runs_max', 'runs_min']
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (466 values, 4 files)
- PASS `g1_unit_tests`: 60 passed in 0.57s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 05:51 UTC, PASS
Commit before this run: 15f2900. The working tree matched that commit.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 103 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (466 values, 4 files)
- PASS `g1_unit_tests`: 60 passed in 0.52s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 05:52 UTC, PASS
Commit before this run: 8d3782d. The working tree matched that commit.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 103 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (466 values, 4 files)
- PASS `g1_unit_tests`: 60 passed in 0.49s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 06:34 UTC, PASS
Commit before this run: 60f8053. The working tree matched that commit.

- PASS `g0_sources_marked`: 16 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 06:35 UTC, PASS
Commit before this run: 60f8053. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 22 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 61 passed in 0.61s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 06:38 UTC, PASS
Commit before this run: 60f8053. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (469 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 61 passed in 0.53s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 06:42 UTC, PASS
Commit before this run: 60f8053. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (469 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 22 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 61 passed in 0.59s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 06:54 UTC, PASS
Commit before this run: 60f8053. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, invalid, inconsistent or with unexpected flags: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (469 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 22 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 61 passed in 0.62s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 06:55 UTC, PASS
Commit before this run: 60f8053. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 103 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (469 values, 4 files)
- PASS `g1_unit_tests`: 61 passed in 0.70s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 07:37 UTC, PASS
Commit before this run: b6666a2. The working tree matched that commit.

- PASS `g0_sources_marked`: 16 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 07:39 UTC, PASS
Commit before this run: b6666a2. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 24 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 61 passed in 0.50s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 07:41 UTC, PASS
Commit before this run: b6666a2. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (469 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 61 passed in 0.56s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 07:45 UTC, PASS
Commit before this run: b6666a2. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (469 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 24 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 61 passed in 0.56s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 07:56 UTC, PASS
Commit before this run: b6666a2. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, invalid, inconsistent or with unexpected flags: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (469 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 24 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 61 passed in 0.56s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 07:58 UTC, PASS
Commit before this run: b6666a2. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 103 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (469 values, 4 files)
- PASS `g1_unit_tests`: 61 passed in 0.58s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 08:47 UTC, PASS
Commit before this run: b27bfd8. The working tree matched that commit.

- PASS `g0_sources_marked`: 17 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 08:49 UTC, PASS
Commit before this run: b27bfd8. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 27 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 62 passed in 0.55s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 08:51 UTC, PASS
Commit before this run: b27bfd8. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (481 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 62 passed in 0.62s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 08:56 UTC, PASS
Commit before this run: b27bfd8. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (481 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 27 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 62 passed in 0.59s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 09:10 UTC, PASS
Commit before this run: b27bfd8. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, invalid, inconsistent or with unexpected flags: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (481 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 27 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 62 passed in 0.66s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 09:11 UTC, PASS
Commit before this run: b27bfd8. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 107 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (481 values, 4 files)
- PASS `g1_unit_tests`: 62 passed in 0.61s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 09:14 UTC, PASS
Commit before this run: 6991756. The working tree matched that commit.

- PASS `g0_sources_marked`: 17 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 09:16 UTC, PASS
Commit before this run: 6991756. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 28 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 67 passed in 0.58s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 09:18 UTC, PASS
Commit before this run: 6991756. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (481 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 67 passed in 0.54s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 09:23 UTC, PASS
Commit before this run: 6991756. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (481 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 28 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 67 passed in 0.70s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 09:36 UTC, PASS
Commit before this run: 6991756. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, invalid, inconsistent or with unexpected flags: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (481 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 28 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 67 passed in 0.61s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 09:37 UTC, PASS
Commit before this run: 6991756. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 107 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 cells, invalid 0, from an older harness 0, recompute: recompute: PASS (481 values, 4 files)
- PASS `g1_unit_tests`: 67 passed in 0.63s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 10:35 UTC, PASS
Commit before this run: 7c381c4. The working tree matched that commit.

- PASS `g0_sources_marked`: 17 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 10:37 UTC, PASS
Commit before this run: 7c381c4. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 90 passed in 0.80s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 10:40 UTC, PASS
Commit before this run: 7c381c4. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (479 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 90 passed in 0.65s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 10:44 UTC, PASS
Commit before this run: 7c381c4. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (479 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 90 passed in 0.64s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 10:58 UTC, PASS
Commit before this run: 7c381c4. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (479 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 90 passed in 0.68s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 10:59 UTC, PASS
Commit before this run: 7c381c4. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 107 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (479 values, 4 files)
- PASS `g1_unit_tests`: 90 passed in 0.71s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 11:37 UTC, PASS
Commit before this run: f1547ef. The working tree matched that commit.

- PASS `g0_sources_marked`: 17 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 11:39 UTC, PASS
Commit before this run: f1547ef. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 94 passed in 0.60s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 11:42 UTC, PASS
Commit before this run: f1547ef. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (488 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 94 passed in 0.70s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 11:46 UTC, PASS
Commit before this run: f1547ef. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (488 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 94 passed in 0.65s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 11:59 UTC, PASS
Commit before this run: f1547ef. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (488 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 94 passed in 0.63s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 12:00 UTC, PASS
Commit before this run: f1547ef. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 111 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (488 values, 4 files)
- PASS `g1_unit_tests`: 94 passed in 0.80s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 12:42 UTC, PASS
Commit before this run: 2bdc32e. The working tree matched that commit.

- PASS `g0_sources_marked`: 17 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 12:44 UTC, PASS
Commit before this run: 2bdc32e. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 97 passed in 0.64s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 12:47 UTC, PASS
Commit before this run: 2bdc32e. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (488 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 97 passed in 0.63s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 12:52 UTC, PASS
Commit before this run: 2bdc32e. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (488 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 97 passed in 0.91s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-11 13:06 UTC, PASS
Commit before this run: 2bdc32e. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (488 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 97 passed in 0.85s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-11 13:07 UTC, PASS
Commit before this run: 2bdc32e. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 111 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (488 values, 4 files)
- PASS `g1_unit_tests`: 97 passed in 0.70s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-11 13:45 UTC, PASS
Commit before this run: dcbfc67. The working tree matched that commit.

- PASS `g0_sources_marked`: 17 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-11 13:47 UTC, PASS
Commit before this run: dcbfc67. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 107 passed in 0.94s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-11 13:50 UTC, PASS
Commit before this run: dcbfc67. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (493 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 107 passed in 0.96s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-11 13:54 UTC, PASS
Commit before this run: dcbfc67. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (493 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 107 passed in 0.79s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-12 14:34 UTC, PASS
Commit before this run: dcbfc67. 1 file differs from that commit: docs/verification-log.md.

- PASS `g0_sources_marked`: 17 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-12 14:44 UTC, PASS
Commit before this run: dcbfc67. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (493 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 29 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 107 passed in 0.87s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-12 14:45 UTC, PASS
Commit before this run: dcbfc67. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 112 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (493 values, 4 files)
- PASS `g1_unit_tests`: 107 passed in 0.61s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-12 15:24 UTC, PASS
Commit before this run: 9785500. The working tree matched that commit.

- PASS `g0_sources_marked`: 17 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-12 15:25 UTC, PASS
Commit before this run: 9785500. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 30 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 111 passed in 0.65s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-12 15:28 UTC, PASS
Commit before this run: 9785500. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (500 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 111 passed in 0.71s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-12 15:32 UTC, PASS
Commit before this run: 9785500. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (500 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 30 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 111 passed in 0.77s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-12 15:43 UTC, PASS
Commit before this run: 9785500. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (500 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 30 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 111 passed in 0.62s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-12 15:44 UTC, PASS
Commit before this run: 9785500. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 113 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (500 values, 4 files)
- PASS `g1_unit_tests`: 111 passed in 0.71s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-12 16:25 UTC, PASS
Commit before this run: f755b0b. The working tree matched that commit.

- PASS `g0_sources_marked`: 17 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-12 16:27 UTC, PASS
Commit before this run: f755b0b. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 30 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 115 passed in 1.63s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-12 16:29 UTC, PASS
Commit before this run: f755b0b. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (503 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 115 passed in 1.58s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-12 16:33 UTC, PASS
Commit before this run: f755b0b. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (503 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 30 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 115 passed in 1.56s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-12 16:44 UTC, PASS
Commit before this run: f755b0b. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (503 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 30 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 115 passed in 1.62s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-12 16:45 UTC, PASS
Commit before this run: f755b0b. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (503 values, 4 files)
- PASS `g1_unit_tests`: 115 passed in 1.64s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-12 17:19 UTC, PASS
Commit before this run: d8874ed. The working tree matched that commit.

- PASS `g0_sources_marked`: 17 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-12 17:20 UTC, PASS
Commit before this run: d8874ed. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 117 passed in 1.49s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-12 17:22 UTC, PASS
Commit before this run: d8874ed. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (503 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 117 passed in 1.58s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-12 17:26 UTC, PASS
Commit before this run: d8874ed. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (503 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 117 passed in 1.51s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-12 17:36 UTC, PASS
Commit before this run: d8874ed. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (503 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 117 passed in 1.56s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-12 17:37 UTC, PASS
Commit before this run: d8874ed. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (503 values, 4 files)
- PASS `g1_unit_tests`: 117 passed in 1.50s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-12 18:03 UTC, PASS
Commit before this run: 53b44d0. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-12 18:05 UTC, PASS
Commit before this run: 53b44d0. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 119 passed in 1.59s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-12 18:07 UTC, PASS
Commit before this run: 53b44d0. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (504 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 119 passed in 1.41s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-12 18:11 UTC, PASS
Commit before this run: 53b44d0. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (504 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 119 passed in 1.59s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-12 18:21 UTC, PASS
Commit before this run: 53b44d0. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (504 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 119 passed in 1.43s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-12 18:22 UTC, PASS
Commit before this run: 53b44d0. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (504 values, 4 files)
- PASS `g1_unit_tests`: 119 passed in 1.45s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-12 19:02 UTC, PASS
Commit before this run: ccb7381. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-12 19:04 UTC, PASS
Commit before this run: ccb7381. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 125 passed in 1.86s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-12 19:07 UTC, PASS
Commit before this run: ccb7381. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (504 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 125 passed in 1.72s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-12 19:11 UTC, PASS
Commit before this run: ccb7381. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (504 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 125 passed in 1.78s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-12 19:22 UTC, PASS
Commit before this run: ccb7381. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (504 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 125 passed in 1.84s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-12 19:24 UTC, PASS
Commit before this run: ccb7381. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (504 values, 4 files)
- PASS `g1_unit_tests`: 125 passed in 1.89s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-12 20:12 UTC, PASS
Commit before this run: 1f8ecf9. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-12 20:14 UTC, PASS
Commit before this run: 1f8ecf9. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 166 passed in 4.06s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-12 20:16 UTC, PASS
Commit before this run: 1f8ecf9. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 166 passed in 4.15s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-12 20:21 UTC, PASS
Commit before this run: 1f8ecf9. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 166 passed in 4.09s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-12 20:32 UTC, PASS
Commit before this run: 1f8ecf9. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 166 passed in 4.09s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-12 20:34 UTC, PASS
Commit before this run: 1f8ecf9. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g1_unit_tests`: 166 passed in 4.20s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-12 21:22 UTC, PASS
Commit before this run: 7df76c2. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-12 21:24 UTC, PASS
Commit before this run: 7df76c2. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 169 passed in 4.31s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-12 21:27 UTC, PASS
Commit before this run: 7df76c2. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 169 passed in 4.12s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-12 21:31 UTC, PASS
Commit before this run: 7df76c2. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 169 passed in 4.34s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-12 21:43 UTC, PASS
Commit before this run: 7df76c2. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 169 passed in 4.29s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-12 21:45 UTC, PASS
Commit before this run: 7df76c2. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g1_unit_tests`: 169 passed in 4.21s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-12 22:43 UTC, PASS
Commit before this run: 5301b9a. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-12 22:45 UTC, PASS
Commit before this run: 5301b9a. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 177 passed in 5.29s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-12 22:47 UTC, PASS
Commit before this run: 5301b9a. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 177 passed in 5.22s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-12 22:52 UTC, PASS
Commit before this run: 5301b9a. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 177 passed in 5.11s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-12 23:04 UTC, PASS
Commit before this run: 5301b9a. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 177 passed in 5.21s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-12 23:06 UTC, PASS
Commit before this run: 5301b9a. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g1_unit_tests`: 177 passed in 5.04s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-12 23:46 UTC, PASS
Commit before this run: fafd0af. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-12 23:48 UTC, PASS
Commit before this run: fafd0af. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 179 passed in 4.83s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-12 23:51 UTC, PASS
Commit before this run: fafd0af. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 179 passed in 4.86s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-12 23:55 UTC, PASS
Commit before this run: fafd0af. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 179 passed in 4.81s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-13 00:10 UTC, PASS
Commit before this run: fafd0af. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 179 passed in 4.91s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-13 00:11 UTC, PASS
Commit before this run: fafd0af. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g1_unit_tests`: 179 passed in 4.93s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-13 00:58 UTC, PASS
Commit before this run: e3dfa24. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-13 01:00 UTC, PASS
Commit before this run: e3dfa24. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 186 passed in 5.17s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-13 01:03 UTC, PASS
Commit before this run: e3dfa24. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 186 passed in 5.19s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-13 01:07 UTC, PASS
Commit before this run: e3dfa24. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 186 passed in 5.35s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-13 01:19 UTC, PASS
Commit before this run: e3dfa24. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 186 passed in 5.05s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-13 01:20 UTC, PASS
Commit before this run: e3dfa24. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (505 values, 4 files)
- PASS `g1_unit_tests`: 186 passed in 5.01s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-14 01:29 UTC, PASS
Commit before this run: dc267ec. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-14 01:31 UTC, PASS
Commit before this run: dc267ec. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 186 passed in 6.30s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-14 01:34 UTC, PASS
Commit before this run: dc267ec. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (506 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 186 passed in 6.31s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-14 01:39 UTC, PASS
Commit before this run: dc267ec. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (506 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 186 passed in 6.78s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-14 01:54 UTC, PASS
Commit before this run: dc267ec. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (506 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 186 passed in 5.91s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-14 01:55 UTC, PASS
Commit before this run: dc267ec. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (506 values, 4 files)
- PASS `g1_unit_tests`: 186 passed in 7.58s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-14 02:31 UTC, PASS
Commit before this run: 54fe21d. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-14 02:33 UTC, PASS
Commit before this run: 54fe21d. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 192 passed in 5.95s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-14 02:36 UTC, PASS
Commit before this run: 54fe21d. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 192 passed in 6.12s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-14 02:41 UTC, PASS
Commit before this run: 54fe21d. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 192 passed in 6.84s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-14 02:56 UTC, PASS
Commit before this run: 54fe21d. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 192 passed in 7.23s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-14 02:58 UTC, PASS
Commit before this run: 54fe21d. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g1_unit_tests`: 192 passed in 6.43s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-14 03:13 UTC, PASS
Commit before this run: a703790. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-14 03:16 UTC, PASS
Commit before this run: a703790. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 195 passed in 6.24s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-14 03:18 UTC, PASS
Commit before this run: a703790. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 195 passed in 6.05s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-14 03:24 UTC, PASS
Commit before this run: a703790. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 195 passed in 6.21s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-14 03:41 UTC, PASS
Commit before this run: a703790. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 195 passed in 6.02s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-14 03:42 UTC, PASS
Commit before this run: a703790. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g1_unit_tests`: 195 passed in 5.97s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-14 04:02 UTC, PASS
Commit before this run: 3474193. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-14 04:04 UTC, PASS
Commit before this run: 3474193. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 200 passed in 7.14s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-14 04:07 UTC, PASS
Commit before this run: 3474193. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 200 passed in 7.58s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-14 04:12 UTC, PASS
Commit before this run: 3474193. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 200 passed in 7.06s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-14 04:31 UTC, PASS
Commit before this run: 3474193. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 200 passed in 7.99s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-14 04:33 UTC, PASS
Commit before this run: 3474193. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 117 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (508 values, 4 files)
- PASS `g1_unit_tests`: 200 passed in 7.87s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-14 17:51 UTC, PASS
Commit before this run: 1d2684a. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-14 17:53 UTC, PASS
Commit before this run: 1d2684a. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 213 passed in 8.25s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-14 17:56 UTC, PASS
Commit before this run: 1d2684a. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 213 passed in 8.45s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-14 18:02 UTC, PASS
Commit before this run: 1d2684a. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 213 passed in 10.08s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-14 18:16 UTC, PASS
Commit before this run: 1d2684a. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 213 passed in 9.01s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-14 18:18 UTC, PASS
Commit before this run: 1d2684a. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 118 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g1_unit_tests`: 213 passed in 9.46s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Publication, 2026-12-14 19:01 UTC

The history of this repository was rewritten for publication (R3-12). Every commit holds the final forms of `corpus/tierA/a12_cmovznz_u64.c`, `corpus/tierA/a15_minmax.c` and the reference `ref_a15` in `ctmcu/functions.py`, two commits that only made these changes were dropped, two commit messages were reworded, and every commit was signed again. Every hash of a commit of this repository that the files of the publication commit and the commit messages name was mapped to the rewritten commit, apart from da2734f and 5b69356 in the first two gate 6 entries, which name commits that the rewrite of R1-1 had already replaced. The trees of the rewritten commits differ from those that the gate entries above ran on only in these three files, whose earlier forms gave the same object code (R1-2, R3-11) and passed the same output checks (R4-2), and for the first two gate 6 entries also in `scripts/gate_checks.py` (R1-1). Apart from this log, the tree of the commit before this entry is that of the commit that the last gate entries name.

## Gate 0, 2026-12-14 19:41 UTC, PASS
Commit before this run: a763956. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-14 19:43 UTC, PASS
Commit before this run: a763956. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 219 passed in 7.77s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-14 19:45 UTC, PASS
Commit before this run: a763956. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 219 passed in 7.90s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-14 19:50 UTC, PASS
Commit before this run: a763956. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 219 passed in 7.88s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-14 20:02 UTC, PASS
Commit before this run: a763956. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 219 passed in 10.07s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-14 20:04 UTC, PASS
Commit before this run: a763956. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 118 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g1_unit_tests`: 219 passed in 11.15s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-14 21:08 UTC, PASS
Commit before this run: ab74723. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-14 21:10 UTC, PASS
Commit before this run: ab74723. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 225 passed in 12.28s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-14 21:14 UTC, PASS
Commit before this run: ab74723. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 225 passed in 11.53s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-14 21:20 UTC, PASS
Commit before this run: ab74723. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 225 passed in 12.34s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-14 21:36 UTC, PASS
Commit before this run: ab74723. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 225 passed in 8.65s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-14 21:37 UTC, PASS
Commit before this run: ab74723. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 118 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g1_unit_tests`: 225 passed in 9.76s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-15 00:11 UTC, PASS
Commit before this run: 0dabcc1. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-15 00:13 UTC, PASS
Commit before this run: 0dabcc1. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 225 passed in 6.41s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-15 00:15 UTC, PASS
Commit before this run: 0dabcc1. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 225 passed in 6.59s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-15 00:18 UTC, PASS
Commit before this run: 0dabcc1. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 225 passed in 6.97s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-15 00:29 UTC, PASS
Commit before this run: 0dabcc1. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 225 passed in 7.55s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-15 00:31 UTC, PASS
Commit before this run: 0dabcc1. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 118 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g1_unit_tests`: 225 passed in 7.75s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 0, 2026-12-15 00:36 UTC, PASS
Commit before this run: 0b753cf. The working tree matched that commit.

- PASS `g0_sources_marked`: 18 sources, unmarked: none
- PASS `g0_background`: missing: none
- PASS `g0_expectations_committed`: untracked: none
- PASS `g0_toolchains_pinned`: 4 toolchains, 20 pinned files and header sets, not matching: none
- PASS `g0_sources_pinned`: not matching: none
- PASS `g0_prose`: prose check: PASS (0 problems)

## Gate 1, 2026-12-15 00:38 UTC, PASS
Commit before this run: 0b753cf. 1 file differs from that commit: docs/verification-log.md.

- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 225 passed in 8.41s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 2, 2026-12-15 00:41 UTC, PASS
Commit before this run: 0b753cf. 1 file differs from that commit: docs/verification-log.md.

- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_unit_tests`: 225 passed in 7.74s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 3, 2026-12-15 00:46 UTC, PASS
Commit before this run: 0b753cf. 1 file differs from that commit: docs/verification-log.md.

- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 225 passed in 7.60s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 4, 2026-12-15 00:58 UTC, PASS
Commit before this run: 0b753cf. 1 file differs from that commit: docs/verification-log.md.

- PASS `g4_protections_complete_and_valid`: 4000 of 4000 cells, the cells of the matrix: True, invalid, inconsistent, with unexpected flags or wrong D1 outputs: 0, from an older harness: 0
- PASS `g4_functions_are_the_breaking_ones`: RQ2 functions with a violation: 10, RQ3 functions: 10
- PASS `g4_variants_reach_the_compiler`: cells whose cc1 line lacks an intended option or define, or has an extra one: 0
- PASS `g4_volatile_barrier_changes_code`: volatile barrier cells with the same object code as plain: 0 of 800
- PASS `g4_two_runs_identical`: compare: IDENTICAL (4000 cells, 0 differences)
- PASS `g4_recompute_planted`: planted miscount P16 caught
- PASS `g3_cases_complete_and_valid`: 276 of 276 cells, the cells of the matrix: True, invalid or with wrong outputs: 0, from an older harness: 0
- PASS `g3_consistent_and_real_flags`: D1 and D2 inconsistent: 0, unexpected cc1 options: 0, ISA problems: 0, function under test or a function it reaches through calls built by the GlobalISel fallback: 0, cells where only other functions fell back: 10
- PASS `g3_expectations`: reproduced: E1, E2, E3, E4, E5, E6, E7, E9, differs: none, without expectation: E8, E10, E11, E12, E13
- PASS `g3_d1_d3_agree`: 96 x86-64 cells, D1 and D3 disagree in 0
- PASS `g3_no_private_finding`: 126 post-fix cells, not clean: 0
- PASS `g3_two_runs_identical`: compare: IDENTICAL (276 cells, 0 differences)
- PASS `g3_recompute_planted`: planted misreading P15 caught
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g2_d1_d2_consistent`: inconsistent cells: 0
- PASS `g2_real_flags`: cells with unexpected cc1 options: 0, with ISA problems: 0
- PASS `g2_two_runs_identical`: compare: IDENTICAL (1360 cells, 0 differences)
- PASS `g2_recompute_planted`: planted miscount P14 caught
- PASS `g1_selftest`: 16 of 16 checks, failing: none
- PASS `g1_planted_faults`: 31 faults, each failing its predicted check: all caught
- PASS `g1_unit_tests`: 225 passed in 7.77s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)

## Gate 6, 2026-12-15 00:59 UTC, PASS
Commit before this run: 0b753cf. 1 file differs from that commit: docs/verification-log.md.

- PASS `g6_docs_present`: missing: none
- PASS `g6_readme_structure`: missing: none
- PASS `g6_claims_table_covers_markers`: 118 README claim keys, not named in docs/claims.md: none
- PASS `g6_links`: broken relative links: none
- PASS `g6_primer_listing`: primer listing: PASS
- PASS `g6_ci_checks`: ci: PASS
- PASS `g2_matrix_complete_and_valid`: 1360 of 1360 cells, the cells of the matrix: True, invalid or with wrong D1 outputs 0, from an older harness 0, recompute: recompute: PASS (509 values, 4 files)
- PASS `g1_unit_tests`: 225 passed in 8.00s
- PASS `g1_lint`: All checks passed!
- PASS `g1_prose`: prose check: PASS (0 problems)
