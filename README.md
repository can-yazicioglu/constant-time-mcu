# constant-time-mcu

This repository compiles small constant-time idioms and one published case for Cortex-M0+, Cortex-M4, Cortex-M33 and RV32IMC with four clang versions and five optimisation levels, and detects where the compiled code branches on a secret.

**It is a detection study.** It decides whether compiled code has secret-dependent control flow. It contains no timing measurement, no attack and no key recovery.

## Main result

![Violating optimisation levels per function and profile, clang 23.1.7](docs/figures/rq2_heatmap.svg)

The heat map shows, for clang 23.1.7, at how many of the five levels (`-O1`, `-O2`, `-O3`, `-Os`, `-Oz`) each function of the corpus branches on its secret. The table counts, for every compiler, how many of the <!--c:rq2_functions-->17<!--/c--> functions branch at one level or more (<!--c:rq2_cells-->1360<!--/c--> cells in all):

| Profile | clang 15.0.6 | clang 17.0.6 | clang 18.1.3 (Ubuntu) | clang 23.1.7 |
|---|---|---|---|---|
| Cortex-M0+ | <!--c:rq2_functions_m0plus_llvm-15.0.6-->6<!--/c--> | <!--c:rq2_functions_m0plus_llvm-17.0.6-->6<!--/c--> | <!--c:rq2_functions_m0plus_ubuntu-clang-18.1.3-->7<!--/c--> | <!--c:rq2_functions_m0plus_llvm-23.1.7-->9<!--/c--> |
| Cortex-M4 | <!--c:rq2_functions_m4_llvm-15.0.6-->0<!--/c--> | <!--c:rq2_functions_m4_llvm-17.0.6-->0<!--/c--> | <!--c:rq2_functions_m4_ubuntu-clang-18.1.3-->0<!--/c--> | <!--c:rq2_functions_m4_llvm-23.1.7-->0<!--/c--> |
| Cortex-M33 | <!--c:rq2_functions_m33_llvm-15.0.6-->0<!--/c--> | <!--c:rq2_functions_m33_llvm-17.0.6-->0<!--/c--> | <!--c:rq2_functions_m33_ubuntu-clang-18.1.3-->0<!--/c--> | <!--c:rq2_functions_m33_llvm-23.1.7-->0<!--/c--> |
| RV32IMC | <!--c:rq2_functions_rv32imc_llvm-15.0.6-->9<!--/c--> | <!--c:rq2_functions_rv32imc_llvm-17.0.6-->2<!--/c--> | <!--c:rq2_functions_rv32imc_ubuntu-clang-18.1.3-->3<!--/c--> | <!--c:rq2_functions_rv32imc_llvm-23.1.7-->3<!--/c--> |

- On the Cortex-M4 and the Cortex-M33, no cell branches on the secret: <!--c:rq2_violations_m4-->0<!--/c--> and <!--c:rq2_violations_m33-->0<!--/c--> of <!--c:rq2_cells_per_profile-->340<!--/c--> cells.
- On the Cortex-M0+ (ARMv6-M, no IT instruction) <!--c:rq2_violations_m0plus-->128<!--/c--> of <!--c:rq2_cells_per_profile-->340<!--/c--> cells branch on the secret, on RV32IMC (no conditional move) <!--c:rq2_violations_rv32imc-->82<!--/c--> of <!--c:rq2_cells_per_profile-->340<!--/c-->. For every Cortex-M0+ cell that branches, the cell of the same function, compiler and level on the Cortex-M4 and on the Cortex-M33 does not branch, and its code contains IT-block instructions (<!--c:rq2_it_where_m0plus_branches_m4-->128<!--/c--> and <!--c:rq2_it_where_m0plus_branches_m33-->128<!--/c--> cells).
- On the Cortex-M0+, <!--c:rq2_most_m0plus-->clang 23.1.7<!--/c--> affects the most functions (<!--c:rq2_functions_m0plus_llvm-23.1.7-->9<!--/c-->), and <!--c:rq2_fewest_m0plus-->clang 15.0.6 and clang 17.0.6<!--/c--> the fewest (<!--c:rq2_functions_m0plus_llvm-15.0.6-->6<!--/c--> each). On RV32IMC, <!--c:rq2_most_rv32imc-->clang 15.0.6<!--/c--> affects the most (<!--c:rq2_functions_rv32imc_llvm-15.0.6-->9<!--/c-->).
- <!--c:rq2_functions_never-->7<!--/c--> of the <!--c:rq2_functions-->17<!--/c--> functions never branch in any cell. Every number is in [docs/results/rq2.md](docs/results/rq2.md).

[docs/primer.md](docs/primer.md) walks through one function on three profiles, with its disassembly.

## Quick start

```
make check
```

This recomputes every table, the heat map and every marked number on this page and in `docs/` from the committed cell logs in `results/`, using the Python standard library only, and fails if anything differs. It also runs the prose check, which takes the list of files from git. To rebuild and rerun every cell, see [Reproduce everything](#reproduce-everything).

## Replication: the Clangover case (RQ1)

In June 2024 a report on the NIST pqc-forum, known as Clangover, showed that clang turns a mask in `poly_frommsg` of the Kyber reference implementation back into a branch on x86 (S5, which S4 Section 2 places on x86-64). The code was fixed in commit 9b8d306 (S6). Two of the papers analyse the case (S3, S4). This repository builds `poly_frommsg` before the fix (b628ba7) and after it, with `KYBER_K=2`, from sources fetched at those commits.

- The expected verdicts are in [config/expected_cases.json](config/expected_cases.json). E1 to E8 were committed before the detectors were committed, E9 and E10 before their cells were added. E11 to E13 were added after a review round had reported their result and carry no expectation. <!--c:rq1_reproduced-->8<!--/c--> of <!--c:rq1_expectations-->8<!--/c--> expectations that have a published source reproduce: the branch on x86-64 with clang 15, 17 and 18 at the flag sets of S5, S3 and S4, no divergence in D1 at plain `-O2` and `-O3` although the branches are in the binary (E2), the fix being clean, the S3 flag set removing the branch with clang 18 at `-O3`, and 64-bit RISC-V branching only with `-fglobal-isel`. S4 Table 1 and its Section 2 name no Clang version for the case, so E3, E6 and E7 assume Clang 18, the version of the qualitative evaluation of S4 (Section 5.1).
- E9 first covered `-O3` and `-Os`. S3 evaluates its flag set at O3 only (Table III), so after a review round the `-Os` cell became E11, which has no expectation. E9 keeps loop unrolling, which S3 disables for its toy examples, `poly_frommsg` among them (Section III-B). E4 disables it with `-fno-unroll-loops`.
- The emulator (D1) and Valgrind (D3) agree in <!--c:rq1_d1_d3_agree-->96<!--/c--> of <!--c:rq1_x86_cells-->96<!--/c--> x86-64 cells.
- With plain `-O2` and `-O3`, D1 finds no divergence, although the secret-dependent branches are still in the binary (E2). The compiled function first compares the two pointers and takes a vectorised path unless `r` and `msg` overlap. Only the scalar path has the branches, no run here makes the buffers overlap, and the choice of path does not depend on the secret. D2 lists the branches that no run executes. This matches the remark in S5. S4 Table 1 counts x86-64 at these levels as affected. Its oracle is static, like D2.
- The fixed code shows no violation in any of its <!--c:rq1_postfix_cells-->126<!--/c--> cells (<!--c:rq1_postfix_violations-->0<!--/c--> violations), on every target tested.
- Extension: the pre-fix code also branches on the Cortex-M0+ at <!--c:rq1_prefix_levels_m0plus-->-O2 and -O3<!--/c--> with <!--c:rq1_prefix_compilers_m0plus-->clang 15.0.6, clang 17.0.6, clang 18.1.3 (Ubuntu) and clang 23.1.7<!--/c--> (<!--c:rq1_prefix_violations_m0plus-->8<!--/c--> of <!--c:rq1_prefix_cells_m0plus-->20<!--/c--> cells), and on RV32IMC at <!--c:rq1_prefix_levels_rv32imc-->-O2 and -O3<!--/c--> with <!--c:rq1_prefix_compilers_rv32imc-->clang 15.0.6<!--/c--> (<!--c:rq1_prefix_violations_rv32imc-->2<!--/c--> of <!--c:rq1_prefix_cells_rv32imc-->20<!--/c-->). The Cortex-M4 and the Cortex-M33 show none (<!--c:rq1_prefix_violations_m4-->0<!--/c--> and <!--c:rq1_prefix_violations_m33-->0<!--/c--> violations).
- The corpus function `ct_frommsg_bits`, written to mirror this loop, gives the same verdict as the real code in <!--c:rq1_mirror_agree-->80<!--/c--> of <!--c:rq1_mirror_cells-->80<!--/c--> microcontroller cells.

Every cell is in [docs/results/rq1.md](docs/results/rq1.md).

## Protections and their cost (RQ3)

For the <!--c:rq3_functions-->10<!--/c--> functions that branch somewhere in RQ2, the repository builds five variants that libraries deploy or papers propose, and compares them with the plain form. The three value barriers follow the libraries' own sources at pinned tags. The first is an empty inline-assembly statement, written as in BoringSSL `value_barrier_w`. The second is the same statement written as `asm volatile`, as in Mbed TLS and mlkem-native. The third is an XOR with a volatile global that holds zero, the fallback of Mbed TLS and mlkem-native. Each barrier sits on the value that the function marks with `CTM_BARRIER32` or `CTM_BARRIER64`: the mask in most functions, the carry in `ct_add128` and the bit that is folded back in `ct_ghash_halve`. The two flag sets are those of S3 and of S3 extended by S4, without `-mllvm --x86-cmov-converter=false`, which controls a pass of the x86 back end. `__builtin_ct_select` is not available in any of the four compilers.

| Variant | Cortex-M0+ | RV32IMC | Removed | Introduced | Median code size (M0+) | Median executed instructions (M0+) |
|---|---|---|---|---|---|---|
| plain | <!--c:rq3_violations_plain_m0plus-->128<!--/c--> | <!--c:rq3_violations_plain_rv32imc-->82<!--/c--> | | | | |
| empty asm barrier | <!--c:rq3_violations_asm_barrier_m0plus-->81<!--/c--> | <!--c:rq3_violations_asm_barrier_rv32imc-->20<!--/c--> | <!--c:rq3_removed_asm_barrier-->109<!--/c--> | <!--c:rq3_introduced_asm_barrier-->0<!--/c--> | <!--c:rq3_size_median_asm_barrier_m0plus-->+12.5%<!--/c--> | <!--c:rq3_insns_median_asm_barrier_m0plus-->+16.7%<!--/c--> |
| empty asm volatile barrier | <!--c:rq3_violations_asm_volatile_barrier_m0plus-->81<!--/c--> | <!--c:rq3_violations_asm_volatile_barrier_rv32imc-->20<!--/c--> | <!--c:rq3_removed_asm_volatile_barrier-->109<!--/c--> | <!--c:rq3_introduced_asm_volatile_barrier-->0<!--/c--> | <!--c:rq3_size_median_asm_volatile_barrier_m0plus-->+12.5%<!--/c--> | <!--c:rq3_insns_median_asm_volatile_barrier_m0plus-->+16.7%<!--/c--> |
| volatile barrier | <!--c:rq3_violations_volatile_barrier_m0plus-->81<!--/c--> | <!--c:rq3_violations_volatile_barrier_rv32imc-->20<!--/c--> | <!--c:rq3_removed_volatile_barrier-->109<!--/c--> | <!--c:rq3_introduced_volatile_barrier-->0<!--/c--> | <!--c:rq3_size_median_volatile_barrier_m0plus-->+60.0%<!--/c--> | <!--c:rq3_insns_median_volatile_barrier_m0plus-->+66.7%<!--/c--> |
| S3 flags | <!--c:rq3_violations_flags_gm_m0plus-->128<!--/c--> | <!--c:rq3_violations_flags_gm_rv32imc-->82<!--/c--> | <!--c:rq3_removed_flags_gm-->0<!--/c--> | <!--c:rq3_introduced_flags_gm-->0<!--/c--> | <!--c:rq3_size_median_flags_gm_m0plus-->+0.0%<!--/c--> | <!--c:rq3_insns_median_flags_gm_m0plus-->+0.0%<!--/c--> |
| S3 and S4 flags | <!--c:rq3_violations_flags_gm_ctgrep_m0plus-->128<!--/c--> | <!--c:rq3_violations_flags_gm_ctgrep_rv32imc-->82<!--/c--> | <!--c:rq3_removed_flags_gm_ctgrep-->0<!--/c--> | <!--c:rq3_introduced_flags_gm_ctgrep-->0<!--/c--> | <!--c:rq3_size_median_flags_gm_ctgrep_m0plus-->+0.0%<!--/c--> | <!--c:rq3_insns_median_flags_gm_ctgrep_m0plus-->+0.0%<!--/c--> |

Violating cells of <!--c:rq3_cells_per_profile-->200<!--/c--> per profile, violations removed and introduced over all profiles, and the median change against the plain form, in the code size of the function in the object file and in the largest number of instructions that a cell executes over its D1 runs. The Cortex-M4 and the Cortex-M33 have no violation in any variant (<!--c:rq3_violations_m4_m33-->0<!--/c--> cells). All costs, per profile, are in [docs/results/rq3.md](docs/results/rq3.md).

- **The flag sets remove none of the violations here** (<!--c:rq3_removed_flags_gm-->0<!--/c--> and <!--c:rq3_removed_flags_gm_ctgrep-->0<!--/c--> of <!--c:rq3_violations_plain-->210<!--/c-->). The object code of the S3 variant is the same as the plain form in <!--c:rq3_same_object_flags_gm-->788<!--/c--> of <!--c:rq3_cells_per_variant-->800<!--/c--> cells (it differs only for <!--c:rq3_changed_functions_flags_gm-->`ct_cmovznz_u64`<!--/c--> at <!--c:rq3_changed_levels_flags_gm-->`-O3`<!--/c-->), and the S3 and S4 variant is the same as the S3 variant in <!--c:rq3_same_object_flags_gm_flags_gm_ctgrep-->800<!--/c--> of <!--c:rq3_pairs_flags_gm_flags_gm_ctgrep-->800<!--/c-->. S3 designed and evaluated its set on x86-64 (Section V). S4 tested it with BearSSL on six platforms, extended it for x86-64, and reports the extended set for x86-64 and for its platforms other than RISC-V (Section 7.3). On x86-64 the full S3 set removes the Clangover branch with clang 18 at `-O3`, as S3 reports (E9: <!--c:rq1_status_E9-->reproduced<!--/c-->), and it does so through the x86 cmov option that the variants here leave out. With `-fno-vectorize` kept in both, the other three flags alone leave the branch in <!--c:rq1_violations_E12-->8<!--/c--> of <!--c:rq1_cells_E12-->8<!--/c--> x86-64 cells (E12), while with the cmov option and without the other two <!--c:rq1_violations_E13-->0<!--/c--> of <!--c:rq1_cells_E13-->8<!--/c--> cells branch (E13). E9 is therefore a control for the full set on x86-64, not for the variants here. S3 names the x86 cmov conversion as the cause of this violation (Section IV-A), and so does S4 (Section 2). The S4 flag `--disable-select-optimize=true` switches off a pass that runs by default only on AArch64 (S4 Section 7.2). For RISC-V, which has no conditional move, S4 recommends assembly or volatile instead (Section 7.3). For its other platforms, among them 32-bit ARM, S4 reports that the extended set removes most of the remaining potential violations (Section 7.3). The Cortex-M0+ result here differs from that. S4 does not say which 32-bit ARM profile it used, and the Cortex-M0+ has no conditional execution. S4 describes how a select becomes a branch on targets without conditional moves (Sections 7.2 and 8.2). This repository did not trace which pass makes each branch.
- **The barriers remove about half of the violations** (<!--c:rq3_barrier_removed_pct-->52%<!--/c-->: <!--c:rq3_removed_asm_barrier-->109<!--/c-->, <!--c:rq3_removed_asm_volatile_barrier-->109<!--/c--> and <!--c:rq3_removed_volatile_barrier-->109<!--/c--> of <!--c:rq3_violations_plain-->210<!--/c-->) and introduce none (<!--c:rq3_introduced_asm_barrier-->0<!--/c-->, <!--c:rq3_introduced_asm_volatile_barrier-->0<!--/c--> and <!--c:rq3_introduced_volatile_barrier-->0<!--/c-->). The three give the same verdict as each other in <!--c:rq3_barrier_same_verdict-->800<!--/c--> of <!--c:rq3_cells_per_variant-->800<!--/c--> cells and remove all violations of <!--c:rq3_barrier_functions_all-->5<!--/c--> functions, some of <!--c:rq3_barrier_functions_some-->3<!--/c--> and none of <!--c:rq3_barrier_functions_none-->2<!--/c-->. Writing the empty barrier as `asm volatile` changes the object code in <!--c:rq3_differ_object_asm_barrier_asm_volatile_barrier-->281<!--/c--> of <!--c:rq3_pairs_asm_barrier_asm_volatile_barrier-->800<!--/c--> cells, but the verdict in none (same verdict in <!--c:rq3_same_verdict_asm_barrier_asm_volatile_barrier-->800<!--/c-->).
- **A barrier only protects what comes after it.** Two cases were inspected in the disassembly (clang 23.1.7, `-O2`). In `ct_add128` on RV32IMC the branch is part of the 64-bit comparison that computes the carry: the code compares the upper words with `beq` before it takes the carry, and the barrier only receives the result. In `ct_is_zero_mask` the barrier sits on the returned mask, where the empty asm barrier does not change the object code in any of its <!--c:rq3_same_object_asm_barrier_ct_is_zero_mask-->80<!--/c--> cells. BoringSSL's `constant_time_is_zero_w`, which this function mirrors, has no barrier. The other cases that keep a violation were not inspected one by one.
- **The volatile barrier costs more than the empty asm barrier**, because it loads the global from memory: median code size <!--c:rq3_size_median_volatile_barrier_m0plus-->+60.0%<!--/c--> against <!--c:rq3_size_median_asm_barrier_m0plus-->+12.5%<!--/c--> on the Cortex-M0+. The functions are small, so a few instructions are a large share.
- On the <!--c:rq3_helper_profiles_barriers-->Cortex-M0+<!--/c--> the barrier variants of <!--c:rq3_helper_callers_barriers-->`ct_ghash_halve`<!--/c--> call <!--c:rq3_helper_functions_barriers-->`__aeabi_lmul`<!--/c--> from [runtime/rt.c](runtime/rt.c), in <!--c:rq3_helper_cells_asm_barrier-->20<!--/c-->, <!--c:rq3_helper_cells_asm_volatile_barrier-->20<!--/c--> and <!--c:rq3_helper_cells_volatile_barrier-->20<!--/c--> cells of the three barriers. Their executed instructions include the helper, their code size does not. The largest increase in executed instructions on that profile, <!--c:rq3_insns_max_asm_barrier_m0plus-->+235.3%<!--/c--> for the empty asm barrier, comes from these cells (<!--c:rq3_insns_max_function_asm_barrier_m0plus-->`ct_ghash_halve`<!--/c-->).

## How it works

**Corpus.** <!--c:rq2_functions-->17<!--/c--> small C functions in [corpus/tierA/](corpus/tierA/), each written the way a library expresses a selection, comparison or conditional update, with a comment that names the library code or paper section it mirrors. The manifest in [ctmcu/functions.py](ctmcu/functions.py) lists each function's secret and public parameters, buffer sizes and a Python reference for the output check. `CTM_BARRIER32` and `CTM_BARRIER64` in [corpus/ctm.h](corpus/ctm.h) mark where a library would put a value barrier.

**Targets and compilers.**

| Profile | Target | Flags |
|---|---|---|
| Cortex-M0+ | `thumbv6m-none-eabi` | `-mcpu=cortex-m0plus -mfloat-abi=soft -mno-unaligned-access` |
| Cortex-M4 | `thumbv7em-none-eabi` | `-mcpu=cortex-m4 -mfloat-abi=soft -mno-unaligned-access` |
| Cortex-M33 | `thumbv8m.main-none-eabi` | `-mcpu=cortex-m33 -mfloat-abi=soft -mno-unaligned-access` |
| RV32IMC | `riscv32-unknown-elf` | `-march=rv32imc -mabi=ilp32 -msmall-data-limit=0` |

Every cell also uses `-std=c11 -ffreestanding -fno-stack-protector -fno-pic -fno-common -fomit-frame-pointer`. The Arm cells pass `-mno-unaligned-access` because clang 23.1.7, unlike the three older versions, does not turn on strict alignment by default for the Cortex-M4 and the Cortex-M33. The compilers are the LLVM release binaries of clang 15.0.6, 17.0.6 and 23.1.7 and the clang 18.1.3 of Ubuntu 24.04. [config/toolchains.json](config/toolchains.json) pins by SHA-256 each release archive and the clang binary unpacked from it, the Ubuntu clang driver and the two LLVM libraries it loads, the top-level headers of each compiler, the linker, the disassembler, and the files of Valgrind that D3 runs (the Debian wrapper `/usr/bin/valgrind`, which D3 starts, the launcher, the Memcheck tool, its preload objects, its default suppressions and the two client request headers). All cells are linked by the same `ld.lld` with [config/ld/cell.ld](config/ld/cell.ld). For every cell the real compiler invocation is read back with `-###` and checked: the optimisation level, the static relocation model, the omitted frame pointer, the absence of stack protection, sanitisers and similar options, every `-mllvm` option, the target CPU, the ABI and the float ABI on the Arm profiles, the ABI and the small data limit on RISC-V, the target CPU on x86-64, on every profile the target features that the profile allows, and that `-fno-vectorize` and `-fno-unroll-loops` took effect where a cell passes them (`check_real_flags` in [ctmcu/toolchains.py](ctmcu/toolchains.py)). Other options of the invocation are recorded with the cell, without the file paths, but not checked. The compilers, the linker, the disassembler and the version check of Valgrind run with only PATH set, so that no variable of the caller's environment, such as CPATH, changes a build or its check (self-tests `smoke_flags` for the cells and `d3_clean_environment` for the D3 driver, and unit tests for the other runs). x86-64 and 64-bit RISC-V serve only as bridges to the published case.

**Detectors.** D1 runs the function of each cell of the three matrices <!--c:runs_min-->27<!--/c--> to <!--c:runs_max-->54<!--/c--> times in the Unicorn emulator with the same public inputs. The secrets of these runs are structured extremes, values from a random generator with a fixed seed, each followed by a copy with one bit flipped (for a secret with a restricted range, a value drawn again from its range, which can equal the first), runs in which declared pairs of secrets are equal and, for a secret with at most 64 possible values, every value. D1 records the address of every executed instruction and reports a violation when two runs differ. Each run also checks the outputs against the Python reference and checks that input buffers are unchanged. D2 disassembles the function with Capstone, marks IT blocks and the instructions they make conditional, and lists as candidates every conditional branch, indirect jump, call and tail call. An IT-block instruction that writes the program counter counts as a conditional branch. Every D1 violation must point at a candidate, or at a branch inside a function that the cell reaches through the listed calls, and a function without candidates must be clean in D1: <!--c:rq2_inconsistent-->0<!--/c--> of <!--c:rq2_cells-->1360<!--/c--> RQ2 cells break this rule. D3 runs x86-64 cells under Valgrind's Memcheck with the secret marked as undefined (S11). It reports a conditional jump, and a value used as a memory address or a jump target, that depends on the secret (controls `ctl_secret_load` and `ctl_secret_indirect_jump`), but not a conditional move (control `ctl_cmov_select`). A Memcheck error of any other kind, a fatal signal, an exit status that does not match the errors or a wrong output of the native run makes the cell invalid, also in a cell with such a report. After a report Valgrind exits with 99 whatever the status of the program, so there an early exit shows as missing outputs. [docs/primer.md](docs/primer.md) explains all three.

**Checks that can fail.** Controls written in assembly on every profile: a branch on the secret (must be flagged), a branch-free select (must be clean), a branch on a public input (must be clean) and, on the Cortex-M4 and the Cortex-M33, an IT-block select (must be clean) and an IT block that returns early on the secret (must be flagged). On x86-64 a select with a conditional move must be clean in D1 and in D3, which records that D3 does not see such a move, a jump through a target chosen by the secret must be flagged by D1 and by D3, and a load from an address chosen by the secret must be clean in D1 and flagged by D3. Thirty-four planted faults (`P01` to `P34`, switched on with `CTMCU_PLANT`) each make the check that is predicted to catch them fail, and gate 1 requires its predictions, together with the three faults of the recompute scripts that gates 2 to 4 plant (`P14` to `P16`), to cover every fault that the code reads. Building a cell twice gives the same object code, and running every matrix twice gives the same record of every cell, field by field. Each phase ends with `scripts/gate.sh N`, which appends its result to [docs/verification-log.md](docs/verification-log.md).

## Limitations

- D1 and D2 see control flow only, and this matters in the corpus: with clang 18.1.3 on the Cortex-M4 and the Cortex-M33, `ct_cmovznz_u64` chooses the address of `x` or `y` with an IT block at every level and loads through it, a secret-dependent address like the one that S1 Section 6.1 reports for `cmovznz4` on armv7 and MIPS. These cells are clean here, as every Cortex-M4 and Cortex-M33 cell of RQ2 is (<!--c:rq2_violations_m4-->0<!--/c--> and <!--c:rq2_violations_m33-->0<!--/c--> violations). D3 would also report a secret used as a memory address (S11 section 4.5.1) or a jump target (controls `ctl_secret_load` and `ctl_secret_indirect_jump`), but none of its <!--c:rq1_d3_reports-->176<!--/c--> reports in RQ1 is of that kind (<!--c:rq1_d3_value_reports-->0<!--/c-->), and it runs on x86-64 only. The driver that D3 builds around the function uses the system C library, linker and GCC runtime objects, which are not pinned. No detector says anything about data-dependent instruction latency (multiplication and division on some cores), caches, branch predictors or power.
- A clean cell is evidence for the tested inputs, not a proof.
- Objects are built freestanding with the stated flags and linked with one linker script, not inside a vendor SDK. Link-time optimisation is not used.
- All four profiles run in Unicorn, so no profile had to be checked with D2 alone. Unicorn does not report a skipped instruction inside an IT block, and its Cortex-M0 model executes IT without a fault. D1 corrects the first and D2 checks the ARMv6-M instruction set for the second (self-tests `it_normalisation_needed`, `m0_model_runs_it` and `isa_m0plus`).
- The barrier variants put the barrier where each corpus function places `CTM_BARRIER32` or `CTM_BARRIER64`. Other placements may behave differently.
- The corpus is small and was written for this study. Functions compiled unchanged from library releases, GCC and further profiles (RV32 with Zicond, AArch64) were not done.
- The Kyber case is tested at the fix commit 9b8d306, not at the current head of the repository.
- The clang 18.1.3 of Ubuntu may carry distribution patches.
- Questions this repository is unsure about, from reading the papers, are listed at the end of [docs/background.md](docs/background.md).

## Reproduce everything

Needs Linux on x86-64 with Python 3.13 (the version tested), git, Valgrind, the clang 18.1.3 of Ubuntu 24.04 (package `clang-18` with `lld-18` and `llvm-18`, checked by SHA-256), about 6 GB of disk and two CPUs.

```
make setup   # fetch the pinned LLVM releases (about 3.8 GB) and the library sources, create .venv from requirements.lock
make gates   # run gates 0 to 4 and 6: controls, planted faults, every matrix twice, the recompute and claims checks
```

The gates take about twenty minutes on two CPUs. `make matrix` runs the cells that are missing from the logs, runs again those that another harness version logged, and drops cells that the matrix no longer specifies. RQ2 and RQ3 write to `results/`. RQ1 writes to `private/cases.jsonl` first and copies the log to `results/` only when every post-fix cell is clean in D1 and not flagged by D3. Deleting a log (for RQ1 the one in `private/`) and running `make matrix` again rebuilds that matrix from scratch. Each cell records the version of the harness that ran it (`HARNESS_VERSION` in `ctmcu/__init__.py`), <!--c:logs_harness-->0.8.0<!--/c--> for every cell of the logs, which is not the version of the repository in CITATION.cff.

## Repository layout

```
corpus/          Tier A functions and ctm.h (barrier macros)
controls/        assembly controls per architecture
runtime/         freestanding helpers linked into every cell (memcpy, 64-bit helpers)
ctmcu/           the harness: build, D1 emulate, D2 static, D3 native, inputs, matrix, self-tests, planted faults
scripts/         command line, fetch scripts, gates, recompute scripts, prose check, primer listing
config/          toolchains, sources, matrix, expected verdicts, linker script
results/         one JSON line per cell: cells.jsonl (RQ2), cases.jsonl (RQ1), protections.jsonl (RQ3)
docs/            primer, background, sources, results tables, heat map, claims, review, verification log
tests/           unit tests of the references, the harness, the matrix runs, the recompute scripts, the gate checks, the prose check and the primer listing
```

## References

The full list, with what was taken from each source and how much of it was read, is in [docs/sources.md](docs/sources.md).

- S1. M. Schneider, D. Lain, I. Puddu, N. Dutly and S. Čapkun. "Breaking Bad: How Compilers Break Constant-Time Implementations". ASIA CCS 2025. doi:10.1145/3708821.3733909.
- S2. L. Gerlach, R. Pietsch and M. Schwarz. "Do Compilers Break Constant-time Guarantees?". Financial Cryptography and Data Security 2025.
- S3. A. Geimer and C. Maurice. "Fun with flags: How Compilers Break and Fix Constant-Time Code". arXiv:2507.06112.
- S4. J. Liu, L. Martínez Gavier, Z. Zhang, M. Böhme and G. Barthe. "Analyzing Compiler-induced Constant-time Violations with Compiler at Scale". IACR ePrint 2026/2653, listed there as IEEE S&P 2027, minor revision.
- S5. A. Purnal. "Compiler-introduced timing leak in Kyber reference implementation". NIST pqc-forum, 3 June 2024.
- S6. pq-crystals/kyber commit 9b8d306 (3 June 2024).

## Licence

MIT for the code of this repository ([LICENSE](LICENSE)). Library sources are fetched at pinned commits and tags by `scripts/fetch_sources.py` and never committed. Their licences are recorded in [config/sources.json](config/sources.json), those of the pinned compilers and tools in [config/toolchains.json](config/toolchains.json), and those of the Python packages, of the code that the corpus mirrors and of the other tools (the linker, the C library and the GCC runtime objects of the D3 driver, Python, pip, git, GNU Make, the shells and the CI actions) in [docs/sources.md](docs/sources.md).

## Citation

See [CITATION.cff](CITATION.cff).
