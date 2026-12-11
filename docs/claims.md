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
| 13 | S3 and S4 analyse the case. | S3 (Section III-C), S4 (Section 2, Table 1), see `docs/background.md` |
| 14 | Pre-fix b628ba7 and post-fix code built with `KYBER_K=2` from sources fetched at those commits. | `config/sources.json`, `scripts/fetch_sources.py`, `ctmcu/cell.py` (`KYBER_FILES`) |
| 15 | Expectations written before the detector ran. 8 of 8 with a source reproduce. | Git history of `config/expected_cases.json` (E1 to E8 committed in 5d080fb, E9 and E10 in ea2b219, each before its cells ran). Keys `rq1_reproduced`, `rq1_expectations`. Gate 3 and gate 4 check `g3_expectations` |
| 16 | D1 and D3 agree in 80 of 80 x86-64 cells. | Keys `rq1_d1_d3_agree`, `rq1_x86_cells`, gate check `g3_d1_d3_agree` |
| 17 | Plain `-O2` and `-O3`: D1 clean, the branches stay in a scalar path that no run executes. | E2 row of `docs/results/rq1.md` (fields `d2_candidates`, `d2_not_executed`), S5 |
| 18 | The fixed code shows no violation in 126 cells. | Keys `rq1_postfix_cells`, `rq1_postfix_violations`, gate check `g3_no_private_finding` |
| 19 | Pre-fix code branches on the Cortex-M0+ at `-O2` and `-O3` with all four compilers, on RV32IMC with clang 15.0.6 at the same levels, not on the Cortex-M4 and Cortex-M33. | Keys `rq1_prefix_violations_*`, `rq1_prefix_cells_*`, table "Extension to the microcontroller profiles" in `docs/results/rq1.md` |
| 20 | `ct_frommsg_bits` gives the same verdict as the real code in 80 of 80 cells. | Keys `rq1_mirror_agree`, `rq1_mirror_cells` |

## Protections (RQ3)

| # | Statement | Backed by |
|---|---|---|
| 21 | Ten functions branch somewhere in RQ2 and get four variants. | Key `rq3_functions`, gate check `g4_functions_are_the_breaking_ones`, `config/matrix.json` |
| 22 | The empty asm barrier follows BoringSSL `value_barrier_w`, Mbed TLS and mlkem-native. The volatile barrier is the fallback of Mbed TLS and mlkem-native. | Library table in `docs/sources.md` (sources fetched at pinned tags), `corpus/ctm.h` |
| 23 | The flag sets are those of S3 and of S3 extended by S4. | S3 Section V, S4 Section 7.3 (`docs/background.md`), `ctmcu/cell.py` (`GM_FLAGS`, `CTGREP_FLAGS`), gate check `g4_variants_reach_the_compiler` |
| 24 | `__builtin_ct_select` is not available in the four compilers. | "Compiler facts" in `docs/sources.md` (checked with `__has_builtin`) |
| 25 | Table of violating cells, removed, introduced and median costs. | Keys `rq3_violations_*`, `rq3_removed_*`, `rq3_introduced_*`, `rq3_size_median_*`, `rq3_insns_median_*`, `rq3_cells_per_profile` |
| 26 | The flag sets remove no violation, the object code is the same in 788 of 800 cells. | Keys `rq3_removed_flags_gm`, `rq3_removed_flags_gm_ctgrep`, `rq3_same_object_flags_gm`, `rq3_same_object_flags_gm_ctgrep`, `rq3_cells_per_variant` |
| 27 | On x86-64 the S3 flags remove the Clangover branch (E9). | Key `rq1_status_E9`, S3 Section V |
| 28 | This fits S4's observation on the expansion of selects on targets without conditional moves. No pass was traced here. | S4 Section 7.1, Table 4 (`docs/background.md`). The repository contains no pass tracing. |
| 29 | The barriers remove 109 of 210 violations and introduce none, all for 5 functions, some for 3, none for 2. | Keys `rq3_removed_asm_barrier`, `rq3_violations_plain`, `rq3_introduced_*`, `rq3_barrier_functions_*` |
| 30 | In `ct_add128` on RV32IMC (clang 23.1.7, `-O2`) the branch is part of the 64-bit comparison before the barrier. | `python3 -I scripts/ctm.py disasm ct_add128 rv32imc llvm-23.1.7 -O2 asm_barrier` prints the code. The D2 list of that cell in `results/protections.jsonl` names the `beq` |
| 31 | In `ct_is_zero_mask` the empty asm barrier does not change the object code in any of 80 cells. BoringSSL's `constant_time_is_zero_w` has no barrier. | Key `rq3_same_object_asm_barrier_ct_is_zero_mask`. BoringSSL `crypto/internal.h` at tag 0.20261208.0 (fetched by `scripts/fetch_sources.py`) |
| 32 | The volatile barrier costs more because it loads the global from memory. Medians +60.0% against +12.5% on the Cortex-M0+. | `corpus/ctm.h` (volatile read), keys `rq3_size_median_volatile_barrier_m0plus`, `rq3_size_median_asm_barrier_m0plus` |

## How it works and limitations

| # | Statement | Backed by |
|---|---|---|
| 33 | The manifest lists parameters, buffer sizes and the reference of each function. | `ctmcu/functions.py` |
| 34 | Profile targets and flags, base flags. | `ctmcu/profiles.py`, `ctmcu/toolchains.py` (`BASE_FLAGS`), field `flags` of every cell |
| 35 | Compilers pinned by SHA-256, one linker, real invocation checked with `-###`. | `config/toolchains.json`, gate check `g0_toolchains_pinned`, `ctmcu/build.py` (`link`), `ctmcu/toolchains.py` (`check_real_flags`), gate checks `g2_real_flags`, `g3_consistent_and_real_flags` |
| 36 | D1 uses 27 to 32 runs per cell and checks outputs, D2 lists candidates, the two agree in every cell. | Keys `rq2_runs_min`, `rq2_runs_max`, `rq2_inconsistent`, `rq2_cells`, `ctmcu/emulate.py`, `ctmcu/static.py`, `ctmcu/cell.py` (`_consistency`) |
| 37 | D3 uses Memcheck with the secret marked undefined. | `ctmcu/native.py`, S11 |
| 38 | Controls on every profile, sixteen planted faults, determinism, gates. | `controls/`, `config/expected_controls.json`, `ctmcu/plant.py` (P01 to P13), `scripts/recompute.py` (P14), `scripts/recompute_more.py` (P15, P16), gate checks `g1_*`, `g2_two_runs_identical`, `g3_two_runs_identical`, `g4_two_runs_identical`, `docs/verification-log.md` |
| 39 | Unicorn does not report a skipped IT-block instruction and its Cortex-M0 model executes IT without a fault. | Self-tests `it_normalisation_needed` and `isa_m0plus` in `ctmcu/selftest.py` |
| 40 | The limits on what the detectors see, on clean verdicts and on freestanding builds. | Design of `ctmcu/` (no memory-address or timing trace) |
| 41 | The Kyber case is tested at 9b8d306, not at the current head. | `config/sources.json` |
| 42 | Requirements and run time of `make setup` and `make gates`. | `Makefile`, `scripts/fetch_toolchains.py`, timings in `docs/verification-log.md` |
