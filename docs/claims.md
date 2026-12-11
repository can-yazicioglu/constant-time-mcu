# Claims

One row per factual statement or number in [README.md](../README.md), with what backs it. Every number that comes from a cell log carries a marker in the README source (`<!--c:KEY-->VALUE<!--/c-->`). `make check` recomputes each such value from `results/*.jsonl` with `scripts/recompute.py` and `scripts/recompute_more.py` and fails if the shown value differs. The same holds for the markers in `docs/primer.md`. The "Backed by" column names the keys of the markers.

## Opening and main result

| # | Statement | Backed by |
|---|---|---|
| 1 | Small constant-time idioms and one published case are compiled for four profiles with four clang versions at five levels. | `config/matrix.json`, `ctmcu/matrix.py` (`rq2_specs`, `case_specs`) |
| 2 | Detection study, no timing measurement, no attack, no key recovery. | The code: `ctmcu/` builds, emulates, disassembles and runs Valgrind. Nothing measures time on hardware or uses a key. |
| 3 | The heat map shows violating levels per function and profile for clang 23.1.7. | `docs/figures/rq2_heatmap.svg`, written by `scripts/recompute.py` (`heatmap_svg`), compared by `make check` |
| 4 | Table of functions with at least one violating level per profile and compiler. | Keys `rq2_functions_<profile>_<compiler>`, `rq2_functions`, `rq2_cells` |
| 5 | No violation on Cortex-M4 and Cortex-M33. | Keys `rq2_violations_m4`, `rq2_violations_m33`, `rq2_cells_per_profile` |
| 6 | 128 of 340 cells on the Cortex-M0+ and 82 of 340 on RV32IMC branch. | Keys `rq2_violations_m0plus`, `rq2_violations_rv32imc` |
| 7 | ARMv6-M has no IT instruction. RV32IMC has no conditional move. | S7 (section 3.3). S10 (Zicond chapter, introduction of the 20240411 version) |
| 8 | Where the Cortex-M0+ branches, the Cortex-M4 and Cortex-M33 cells use IT-block instructions. | Keys `rq2_it_where_m0plus_branches_m4`, `rq2_it_where_m0plus_branches_m33` (field `d2_predicated`) |
| 9 | Clang 23.1.7 affects the most functions on the Cortex-M0+, clang 15.0.6 on RV32IMC. | Keys `rq2_functions_m0plus_*`, `rq2_functions_rv32imc_llvm-15.0.6` |
| 10 | 7 of 17 functions never branch. | Keys `rq2_functions_never`, `rq2_functions` |

## Quick start

| # | Statement | Backed by |
|---|---|---|
| 11 | `make check` recomputes every table, the heat map and every marked number with the standard library only and fails on a difference. | `Makefile`, `scripts/recompute.py` (imports only the standard library and `scripts/recompute_more.py`), planted faults P14, P15 and P16 (gates 2 to 4) |

## Replication (RQ1)

| # | Statement | Backed by |
|---|---|---|
| 12 | Clangover was reported on the NIST pqc-forum in June 2024 for `poly_frommsg` on x86-64. Fixed in 9b8d306. | S5, S6 |
| 13 | S3 and S4 analyse the case. | S3 (Sections III-C and IV-A), S4 (Section 2, Table 1), see `docs/background.md` |
| 14 | Pre-fix b628ba7 and post-fix code built with `KYBER_K=2` from sources fetched at those commits. | `config/sources.json`, `scripts/fetch_sources.py`, `ctmcu/cell.py` (`KYBER_FILES`) |
| 15 | E1 to E8 committed before any detector ran, E9 and E10 before their own cells, E11 to E13 after a review round, without expectation. 8 of 8 with a source reproduce. | Git history: `config/expected_cases.json` with E1 to E8 in 5d080fb, E9 and E10 in ea2b219, the cells of E9 and E10 first in `ctmcu/matrix.py` in 9304bcd. The comment of `config/expected_cases.json` for E11 to E13. Keys `rq1_reproduced`, `rq1_expectations`. Gate checks `g3_expectations` |
| 16 | E3, E6 and E7 assume Clang 18, the version of the qualitative evaluation of S4. | S4 Section 5.1, S4 Table 1 and Section 2 (no version named) |
| 17 | The `-Os` cell of E9 became E11, because S3 evaluates its flags at O3 only. | S3 Section V, Table III. Comment and E11 in `config/expected_cases.json` |
| 18 | D1 and D3 agree in 96 of 96 x86-64 cells. | Keys `rq1_d1_d3_agree`, `rq1_x86_cells`, gate check `g3_d1_d3_agree` |
| 19 | Plain `-O2` and `-O3`: D1 clean, the branches stay in a scalar path that runs only when `r` and `msg` overlap, which the function tests on the pointers. S4 Table 1 counts these levels as affected, its oracle is static. | E2 row of `docs/results/rq1.md` (fields `d2_candidates`, `d2_not_executed`). The disassembly of any plain `-O2` pre-fix x86-64 cell (two pointer comparisons at the entry). S5, S4 (Section 2, Table 1, Section 4) |
| 20 | The fixed code shows no violation in 126 cells. | Keys `rq1_postfix_cells`, `rq1_postfix_violations`, gate check `g3_no_private_finding` |
| 21 | Pre-fix code branches on the Cortex-M0+ at `-O2` and `-O3` with all four compilers, on RV32IMC with clang 15.0.6 at the same levels, not on the Cortex-M4 and Cortex-M33. | Keys `rq1_prefix_violations_*`, `rq1_prefix_cells_*`, table "Extension to the microcontroller profiles" in `docs/results/rq1.md` |
| 22 | `ct_frommsg_bits` gives the same verdict as the real code in 80 of 80 cells. | Keys `rq1_mirror_agree`, `rq1_mirror_cells` |

## Protections (RQ3)

| # | Statement | Backed by |
|---|---|---|
| 23 | Ten functions branch somewhere in RQ2 and get five variants. | Key `rq3_functions`, gate check `g4_functions_are_the_breaking_ones`, `config/matrix.json` |
| 24 | The empty asm barrier is written as BoringSSL `value_barrier_w` writes it, the second barrier as `asm volatile`, as Mbed TLS and mlkem-native write it. The volatile barrier is the fallback of Mbed TLS and mlkem-native. | Library table in `docs/sources.md` (sources fetched at pinned tags), `corpus/ctm.h` (`CTM_VARIANT_ASM`, `CTM_VARIANT_ASM_VOLATILE`, `CTM_VARIANT_VOLATILE`) |
| 25 | Where each barrier sits: the mask, the carry of `ct_add128`, the bit of `ct_ghash_halve`. | `corpus/tierA/*.c` (`CTM_BARRIER32`, `CTM_BARRIER64`) |
| 26 | The flag sets are those of S3 and of S3 extended by S4, without the x86 cmov option. | S3 Section V, S4 Section 7.3 (`docs/background.md`), `ctmcu/cell.py` (`GM_FLAGS`, `CTGREP_FLAGS`, `GM_X86`), gate check `g4_variants_reach_the_compiler` |
| 27 | `__builtin_ct_select` is not available in the four compilers. | "Compiler facts" in `docs/sources.md` (checked with `__has_builtin`) |
| 28 | Table of violating cells, removed, introduced and median costs. | Keys `rq3_violations_*`, `rq3_removed_*`, `rq3_introduced_*`, `rq3_size_median_*`, `rq3_insns_median_*`, `rq3_cells_per_profile` |
| 29 | The flag sets remove no violation. The S3 variant has the same object code as the plain form in 788 of 800 cells, differing only for `ct_cmovznz_u64` at `-O3`, and the S3 and S4 variant the same as the S3 variant in 800 of 800. | Keys `rq3_removed_flags_gm`, `rq3_removed_flags_gm_ctgrep`, `rq3_same_object_flags_gm`, `rq3_cells_per_variant`, `rq3_changed_functions_flags_gm`, `rq3_changed_levels_flags_gm`, `rq3_same_object_flags_gm_flags_gm_ctgrep`, `rq3_pairs_flags_gm_flags_gm_ctgrep` |
| 30 | S3 designed and evaluated its set on x86-64. S4 extended it for x86-64 and tested both sets with BearSSL on six platforms. The full S3 set removes the Clangover branch with clang 18 at `-O3` (E9), through its x86 cmov option: with `-fno-vectorize` in both, the other three flags leave the branch in 8 of 8 cells (E12), the cmov option without the other two in 0 of 8 (E13). E9 is a control for the full set on x86-64 only. | S3 Section V, S4 Section 7.3. Keys `rq1_status_E9`, `rq1_violations_E12`, `rq1_cells_E12`, `rq1_violations_E13`, `rq1_cells_E13`. Flag sets of E12 and E13 in `config/expected_cases.json` |
| 31 | S3 and S4 name the x86 cmov conversion as the cause. SelectOptimize runs by default only on AArch64. S4 recommends assembly or volatile for RISC-V and reports that the extended set removes most remaining potential violations on its other platforms. S4 does not name its 32-bit ARM profile. S4 describes how selects become branches without conditional moves. | S3 Section IV-A. S4 Sections 2, 5.1, 7.2, 7.3 and 8.2 (`docs/background.md`). The repository contains no pass tracing. |
| 32 | The barriers remove 109 of 210 violations and introduce none, all for 5 functions, some for 3, none for 2. | Keys `rq3_removed_asm_barrier`, `rq3_violations_plain`, `rq3_introduced_*`, `rq3_barrier_functions_*` |
| 33 | Writing the empty barrier as `asm volatile` changes the object code in 281 of 800 cells and the verdict in none. | Keys `rq3_differ_object_asm_barrier_asm_volatile_barrier`, `rq3_pairs_asm_barrier_asm_volatile_barrier`, `rq3_same_verdict_asm_barrier_asm_volatile_barrier` |
| 34 | In `ct_add128` on RV32IMC (clang 23.1.7, `-O2`) the branch is part of the 64-bit comparison before the barrier. | `.venv/bin/python -I scripts/ctm.py disasm ct_add128 rv32imc llvm-23.1.7 -O2 asm_barrier` prints the code after `make setup`. The D2 list of that cell in `results/protections.jsonl` names the `beq` |
| 35 | In `ct_is_zero_mask` the empty asm barrier does not change the object code in any of 80 cells. BoringSSL's `constant_time_is_zero_w` has no barrier. | Key `rq3_same_object_asm_barrier_ct_is_zero_mask`. BoringSSL `crypto/internal.h` at tag 0.20261208.0 (fetched by `scripts/fetch_sources.py`) |
| 36 | The volatile barrier costs more because it loads the global from memory. Medians +60.0% against +12.5% on the Cortex-M0+. | `corpus/ctm.h` (volatile read), keys `rq3_size_median_volatile_barrier_m0plus`, `rq3_size_median_asm_barrier_m0plus` |
| 37 | On the Cortex-M0+ the barrier variants of `ct_ghash_halve` call `__aeabi_lmul` (20 cells per variant), and the largest increase in executed instructions comes from these cells. | Keys `rq3_helper_functions_asm_barrier`, `rq3_helper_cells_asm_barrier`, `rq3_insns_max_asm_barrier_m0plus`, `rq3_insns_max_function_asm_barrier_m0plus` (field `d2_reachable`), `runtime/rt.c` |

## How it works and limitations

| # | Statement | Backed by |
|---|---|---|
| 38 | The manifest lists parameters, buffer sizes and the reference of each function. | `ctmcu/functions.py` |
| 39 | Profile targets and flags, base flags, `-mno-unaligned-access` because clang 23.1.7 does not turn on strict alignment by default for the Cortex-M4 and the Cortex-M33. | `ctmcu/profiles.py`, `ctmcu/toolchains.py` (`BASE_FLAGS`), field `flags` of every cell. `clang -###` of the four compilers without the option (`+strict-align` missing only for clang 23.1.7 on these two profiles), `docs/review.md` |
| 40 | What is pinned by SHA-256 (also the headers of each compiler and the Valgrind files of D3), one linker, what the check of the real invocation covers. | `config/toolchains.json`, gate check `g0_toolchains_pinned`, `ctmcu/toolchains.py` (`pinned_files`, `check_real_flags`), `ctmcu/build.py` (`link`), gate checks `g2_real_flags`, `g3_consistent_and_real_flags` |
| 41 | D1 uses 27 to 54 runs per cell: structured extremes, random values each followed by a copy with one bit flipped, every value of small secret domains. It checks outputs and input buffers. D2 marks IT blocks and lists candidates, among them IT-block instructions that write the PC and tail calls, and requires every code byte to be decoded. The two agree in every cell, also through callees. | Keys `rq2_runs_min`, `rq2_runs_max`, `rq2_inconsistent`, `rq2_cells`, `ctmcu/inputs.py`, `ctmcu/emulate.py`, `ctmcu/static.py`, `ctmcu/cell.py` (`_compare`, `_consistency`), `tests/test_harness.py`, self-test `undecodable_code`, planted fault P21 |
| 42 | D3 uses Memcheck with the secret marked undefined. It reports a jump or an address that depends on the secret, not a conditional move. Any other Memcheck error makes the cell invalid. | `ctmcu/native.py`, `ctmcu/cell.py` (`valid`), S11 (sections 4.2.2 and 4.5.1), control `ctl_cmov_select` in `config/expected_controls.json`, self-test `controls_d3` |
| 43 | Controls on every profile, the IT controls on the Cortex-M4 and the Cortex-M33, the conditional move control on x86-64, twenty-one planted faults, determinism, gates. | `controls/`, `config/expected_controls.json`, `ctmcu/plant.py` (P01 to P13 and P17 to P21), `scripts/recompute.py` (P14), `scripts/recompute_more.py` (P15, P16), gate checks `g1_*`, `g2_two_runs_identical`, `g3_two_runs_identical`, `g4_two_runs_identical`, `docs/verification-log.md` |
| 44 | D1 and D2 see control flow only. D3 would also report a secret used as an address, none of its 176 reports is of that kind. | S11 (section 4.5.1). Keys `rq1_d3_reports`, `rq1_d3_address_reports` (field `d3_report_counts`) |
| 45 | Unicorn does not report a skipped IT-block instruction and its Cortex-M0 model executes IT without a fault. | Self-tests `it_normalisation_needed`, `m0_model_runs_it` and `isa_m0plus` in `ctmcu/selftest.py` |
| 46 | The limits on clean verdicts and on freestanding builds. | Design of `ctmcu/` (no timing trace, no vendor SDK, no link-time optimisation) |
| 47 | The Kyber case is tested at 9b8d306, not at the current head. | `config/sources.json` |
| 48 | Requirements and run time of `make setup` and `make gates`. What `make matrix` reruns, and where RQ1 writes first. | `Makefile`, `scripts/fetch_toolchains.py`, `scripts/ctm.py`, `ctmcu/matrix.py` (`release_cases`), timings in `docs/verification-log.md` |
| 49 | Licences of the code of this repository, of the fetched library sources, of the compilers and tools, of the Python packages and of the code that the corpus mirrors. | `LICENSE`, `config/sources.json`, `config/toolchains.json`, "Code that the corpus mirrors" and "Tools and Python packages" in `docs/sources.md` |
