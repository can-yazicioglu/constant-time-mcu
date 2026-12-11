# Review rounds

After the documentation was written, the repository went through review rounds. Each round read only the repository, without the history of the build. Round 1 looked for bugs, wrong verdicts, untested paths and breaches of the conduct rules (detection only, no attack code, no contact, third-party code fetched and never committed). Round 2 checked every sentence of the README, the primer and the background notes against the evidence in this repository and against the papers. Rounds 3 to 11 repeated both kinds of review on the fixed repository. Every finding and its fix are listed below. Where a later round corrected an earlier entry, the entry says so. Counts that the current cell logs give carry markers and are recomputed by `make check`, also in entries of earlier rounds that report a check whose result the logs now hold, such as R2-18. Counts that describe earlier logs or a one-off check that the logs do not hold, such as the 4,820 cells of rounds 1 and 2, are historical: they were checked against the git history and are not recomputed. Rounds continue until one finds nothing material.

## Rounds 1 and 2 (11 Dec 2026)

Round 1 reported no published verdict or number as wrong. It found two breaches of the repository's own rules and several gaps in the harness. Round 2 found seven statements that were wrong or not backed by their source and fourteen smaller ones. Each finding below names the fix. After the harness fixes, every matrix was run again: no verdict changed in any of the 4,820 cells that existed before, see "Effect on the results" at the end.

### Rules

- **R1-1.** A gate check held a list of words that do not belong in the text of this repository, so the list broke the rule that it checked. The check and its list were removed, also from the three commits that held them, and the scan now runs outside the repository in the release audit. The two gate 6 entries of 11 Dec 2026 in [verification-log.md](verification-log.md) still name that check and two commits that the rewrite replaced. Those commits are now 522b58e and 5b9a0c4, whose trees differ from the replaced ones only in `scripts/gate_checks.py`.
- **R1-2.** The equality mask in `corpus/tierA/a12_cmovznz_u64.c` repeated `FStar_UInt64_eq_mask` of the karamel library used by HACL\* line for line, with its names, while the comment called it this repository's own. The function now computes the mask in its own form, and the comment names the origin. The object code is the same in all 400 cells that the function had then.

### Harness

- **R1-3.** The Kyber files were compiled with `-w`, which also hid clang's report that GlobalISel fell back to SelectionDAG, so the check for such a fallback could not fail. The files are now compiled with the default warnings, the reports are read per function, and a cell is invalid only if the function under test fell back (round 7 added the functions that it reaches through calls, R7-2). `poly_frommsg` never does. Other functions of `poly.c`, `cbd.c` and `verify.c` do, in <!--c:rq1_fallback_cells-->10<!--/c--> of the <!--c:rq1_globalisel_cells-->10<!--/c--> `-fglobal-isel` cells, and `invntt` of `ntt.c` does in <!--c:rq1_fallback_cells_invntt-->2<!--/c--> cells (corrected in round 3). Self-test `globalisel_fallback_seen` and planted fault P19 show that the reader works. The earlier gate entries that report "GlobalISel fallbacks: 0" came from the check that could not fail.
- **R1-4.** D2 did not count an IT-block instruction that writes the program counter, such as `popeq {r4, r5, r7, pc}`, as a branch, and it would have counted `bicne` or `bfieq` as one. D2 now removes the condition suffix before it decides, following the list of PC-writing instructions in S9. The effect was on D2's lists only: in the cells concerned D1 was clean, so the consistency check had nothing to explain. Unit tests in `tests/test_harness.py` cover these cases.
- **R1-5.** Clang 15, 17 and 18 enable `+strict-align` for the Cortex-M4 and the Cortex-M33 by default, clang 23.1.7 does not. All Arm cells now pass `-mno-unaligned-access`, and the check of the real invocation compares the target features that the cc1 line enables with the set the profile allows, which also checks that RV32IMC has no Zicond, atomic or floating point feature. Planted fault P20 drops the option and must fail the check.
- **R1-6.** The inputs did not cover every value of small secret domains: `ct_table_scan` saw 11 of its 16 indices and `ct_decompose_wrap` 19 of its 45 values. A secret scalar with at most 64 values now takes every value. The earlier runs of every function stay as they were.
- **R1-7.** The README said that on x86-64 at plain `-O2` and `-O3` only the vectorised path runs "for these inputs". The function chooses the path by comparing the two pointers, and takes the scalar path only when `r` and `msg` overlap. The README now says so.
- **R1-8.** On the Cortex-M0+ the barrier variants of `ct_ghash_halve` call `__aeabi_lmul` of `runtime/rt.c`. Their executed instructions include the helper, their code size does not, and the largest increase in executed instructions on that profile comes from these cells. The README and `docs/results/rq3.md` now say so.
- **R1-9.** For the LLVM releases only the archive was pinned, and for the clang of Ubuntu only the driver, which loads LLVM from two shared libraries. The pins now cover the unpacked clang of each release, the Ubuntu driver with both libraries, `ld.lld` and `llvm-objdump`. Gate 0, CI and the fetch script check them. Round 3 added the headers of each compiler and the Valgrind files (R3-9).
- **R1-10.** The copy of the RQ1 results to `results/` stopped on a D1 violation in post-fix code, but not on a D3 report. It now stops on both.
- **R1-11.** D2 printed Thumb call targets as `#0x...` and RISC-V call targets as offsets, without resolving them, did not list tail calls, did not count `jal t0` as a call, and the consistency check accepted a divergence inside any other function as long as D2 listed some call. Targets are now absolute and named, tail calls and `jal t0` count as calls, and a divergence outside the function is consistent only inside a function that the cell reaches through the listed calls.
- **R1-12.** The output check did not check that input buffers stay unchanged. It does now.
- **R1-13.** The comment of `ct_cmov_buf` did not say that Kyber's `cmov` applies an empty asm statement to its condition before the negation, at both pinned commits, while the plain form here has none. It does now.
- **R1-14.** The D3 marking of the secret and the instruction set check of D2 had no planted fault. P17 and P18 now cover them. Self-test `m0_model_runs_it` shows that Unicorn's Cortex-M0 model executes IT without a fault, which the README states.
- **R1-15.** The gate 1 and gate 2 entries of the verification log name a commit that did not yet hold all the code they tested. Each entry now says whether the working tree matched the commit it names.
- **R1-16.** RV32IMC cells had no instruction set check. The target feature check of R1-5 covers the compiler side, and D2 now also rejects atomic, floating point and Zicond instructions in RV32IMC code. Round 3 found that Capstone 5 does not decode Zicond at all, so that part of the check could not fire (R3-8), and round 9 that `lr.w` and `sc.w` passed until then (R9-1).

### Statements

- **R2-1.** E9, the positive control for the flag variants, used the full S3 set with `-mllvm --x86-cmov-converter=false`, which the variants leave out on the microcontroller profiles. On x86-64 the other three flags alone leave the branch (now E12, <!--c:rq1_violations_E12-->8<!--/c--> of <!--c:rq1_cells_E12-->8<!--/c--> cells) and the cmov option alone removes it (now E13, <!--c:rq1_violations_E13-->0<!--/c--> of <!--c:rq1_cells_E13-->8<!--/c-->). Round 3 found that E13 left out `-fno-vectorize` and redefined it (R3-2). The README now says that the S3 set works on x86-64 through that option, that S3 (Section IV-A) and S4 (Section 2) name the x86 cmov conversion as the cause, and that E9 is not a control for the variants here.
- **R2-2.** S3 evaluates its flags at O3 only (Section V, Table III), so E9's `-Os` cell had no source. It is now E11, without an expectation.
- **R2-3.** S4 Table 1 and Section 2 name no Clang version and no `-march`. E3, E6 and E7 assume Clang 18 from S4 Section 5.1. The README, the background notes and the list of open points now say so.
- **R2-4.** That seven of the eleven passes of S4 are new is S4's own marking in Table 4, while the S3 flag set already switches off the select-to-branch conversion of CodeGenPrepare. The descriptions of the passes are in S4 Section 7.2, not 7.1. Both are corrected.
- **R2-5.** The README did not say that both flag sets were designed for x86-64, that S4 recommends assembly or volatile for RISC-V, and that for its other platforms, among them 32-bit ARM, S4 reports that the extended set removes most remaining potential violations. It now says this and that the Cortex-M0+ result differs, as well as that the two flag variants give the same object code in <!--c:rq3_same_object_flags_gm_flags_gm_ctgrep-->800<!--/c--> of <!--c:rq3_pairs_flags_gm_flags_gm_ctgrep-->800<!--/c--> cells and that the S3 variant is the same as the plain form in <!--c:rq3_same_object_flags_gm-->788<!--/c--> of <!--c:rq3_cells_per_variant-->800<!--/c-->.
- **R2-6.** "each pinned by SHA-256" overstated what was pinned. See R1-9.
- **R2-7.** "27 to 32 different secrets" counted runs, not distinct secrets. The README and the primer now say runs.
- **R2-8 and R2-10.** "LLVM expands a select into a branch" was too general and cited S4 Section 7.1. The primer now says that a select that survives to instruction selection becomes a branch on targets without conditional moves, with S4 Sections 7.2 and 8.2 (corrected in rounds 3 and 4, R3-13 and R4-7).
- **R2-9.** The primer cited S8 Table 3-1 for what IT does, which that table does not say, and the IT section of S9 had not been read. It has now been read, and the primer cites it.
- **R2-11.** By S7 Table 3.1 both Cortex-M0+ paths of the worked example take six cycles. The primer now says that the example shows a difference in control flow, not in time.
- **R2-12.** The primer now says that `ct_sel_and_or` mirrors BoringSSL's select without its value barrier.
- **R2-13.** "The detectors see control flow only" is not true of D3, which Memcheck lets see a secret used as an address (S11 section 4.5.1). None of the D3 reports here is of that kind. The README and the primer now say so. The number of reports given then was too low (R3-1).
- **R2-14.** See R1-14.
- **R2-15.** Quick start now says "every marked number".
- **R2-16.** "a default that a driver adds on its own cannot slip in" was not true. The README now lists what the check of the real invocation covers.
- **R2-17.** `make matrix` stopped after a time budget and did not explain where RQ1 writes. It now runs without a limit, and the README describes the RQ1 path. A fresh clone also failed on its first RQ1 run because `private/` did not exist, which is fixed.
- **R2-18.** The barrier is written as BoringSSL writes it, without `volatile`, while Mbed TLS and mlkem-native write `asm volatile`, and in `ct_add128` and `ct_ghash_halve` it sits on a carry and a bit, not on a mask. The README now says so. A check during the rounds rebuilt the <!--c:rq3_cells_per_variant-->800<!--/c--> empty asm barrier cells with `__asm__ volatile`: the object code differs in <!--c:rq3_differ_object_asm_barrier_asm_volatile_barrier-->281<!--/c--> cells and the verdict in none. Round 3 made this check a variant of RQ3 (R3-14).
- **R2-19.** The comment of `config/expected_cases.json` gave 11 Dec 2026 for E9 and E10, which were committed on 10 Dec 2026 (ea2b219). It is corrected.
- **R2-20.** Corrections to the background notes: the venue status of S4, the levels of S2 Figure 3b, the section in which S2 uses "key-dependent", the libraries to which the flag counts of S4 apply, "names" instead of "targets", and open point 5, which E2 answers.
- **R2-21.** The README now says that S4 Table 1 counts plain `-O2` and `-O3` on x86-64 as affected and that its oracle is static, like D2.

### Found while fixing

- Two local functions of a linked cell could share a name (the machine outliner names its functions `OUTLINED_FUNCTION_0` in every object), and only one was kept, so a call to the other could not be resolved. A second local function of the same name now gets its address appended. This concerned one RQ1 cell.

### Effect on the results

All three matrices were run again with harness 0.2.0. In the 4,820 cells that existed before, no D1, D2 consistency, D3 or validity verdict changed. The object code changed in the clang 23.1.7 cells of the Cortex-M4 and the Cortex-M33, through `-mno-unaligned-access`. The number of runs grew for `ct_table_scan` and `ct_decompose_wrap`, so the largest number of runs per cell is now <!--c:runs_max-->54<!--/c-->. D2's lists grew where an IT block ends in a conditional return and where a call or tail call was not counted before. RQ1 gained the cells of E12 and E13 (<!--c:rq1_cells_E12-->8<!--/c--> and <!--c:rq1_cells_E13-->8<!--/c-->).

## Round 3 (11 Dec 2026)

Round 3 reported no published verdict as wrong. It found one number that was too low, one cell set that changed two things at once, gaps in the checks of D2, D3 and the pins, and statements that were too general or not sourced.

### Results and harness

- **R3-1.** D3 kept at most ten reports per cell, and the README counted the kept ones: <!--c:rq1_d3_kept_reports-->136<!--/c--> reports in RQ1. Counted in full there are <!--c:rq1_d3_reports-->176<!--/c-->, none of them a secret used as an address (<!--c:rq1_d3_value_reports-->0<!--/c-->). Each cell now stores the number of reports of each kind (`d3_report_counts`), and the README uses it. Round 4 named the second kind more exactly (R4-11).
- **R3-2.** E13, the cmov option of the S3 set without the other two flags, left out `-fno-vectorize` at `-O3`, so its cells changed two things against E12. E13 now keeps `-fno-vectorize` in every cell, like E12. The result is the same: <!--c:rq1_violations_E13-->0<!--/c--> of <!--c:rq1_cells_E13-->8<!--/c--> cells branch.
- **R3-3.** D3 did not use Memcheck's exit status, so a Memcheck error of another kind, such as an invalid read, could leave a cell clean. Such a cell is now invalid, and the exit status and the Valgrind version are stored with the cell. Round 4 found that this held only for a cell without a report (R4-1). The description of D3 said that Memcheck reports a conditional move on the secret. It does not, as the new x86-64 control `ctl_cmov_select` shows: it must be clean in D1 and in D3 and records that no report comes. The reason that this entry gave until round 10 claimed more than S11 says (R10-1).
- **R3-4.** No control had an IT block that writes the program counter under a condition on the secret. The control `ctl_it_return` on the Cortex-M4 and the Cortex-M33 returns early from an IT block when the secret bit is set. It must be flagged, and D2 must list the conditional return.
- **R3-5.** Two runs of a matrix were compared without the hashes of the linked objects and of the runtime, and without the harness version, so a cell run by an older harness could stay in a log. These fields are now compared, a cell logged by another harness version is run again, and the gates fail on one.
- **R3-6.** The fetch script checked the pins of the LLVM releases only. It now checks every pin, the system compiler and the tools included.

### D2

- **R3-7.** D2 lists IT blocks but does not count them as candidates. They serve the IT normalisation of D1 and the field `d2_predicated`, not the consistency check (corrected in round 5). The README said "IT blocks on D2's list". It now says which instructions are candidates.
- **R3-8.** D2 did not check that it had decoded every code byte of a function. Capstone 5 does not decode the Zicond instructions, so a Zicond instruction would hide every instruction after it. D2 now compares the decoded bytes with the code bytes of the function, without its literal pools, and a cell with a byte it could not decode is invalid. Self-test `undecodable_code` and planted fault P21 show that the check works. Every cell of the three matrices is decoded in full.

### Pins and licences

- **R3-9.** The headers of each compiler and the Valgrind files that D3 uses were not pinned. Both are now pinned in `config/toolchains.json`, the headers with one hash over the files at the top level of the include directory. A first version also hashed the subdirectories and failed in CI, whose runner has other files there, which no cell includes.
- **R3-10.** The licences of the Python packages, of the LLVM tools and of Valgrind and its client request headers were not recorded, and codespell was pinned but not run. The licences are now in [sources.md](sources.md) and `config/toolchains.json`, and `make spell` runs codespell, also in CI.
- **R3-11.** `ct_minmax` followed the `minmax` function of the HAETAE reference code, which a reply in the S5 thread shows, too closely. It is written again in this repository's own form, with the same object code in all <!--c:cells_ct_minmax-->80<!--/c--> cells. [sources.md](sources.md) now lists, for every corpus function, the code or paper it follows, the licence of that code and how close the function is (completed in rounds 4 and 5, R4-8 and R5-1).
- **R3-12.** The commits before the fix of R1-2 still hold the earlier form of `ct_cmovznz_u64`, and those before R3-11 the earlier form of `ct_minmax`. Before publication the history is rewritten so that no commit holds either, and the commit hashes named in this repository are mapped to the rewritten commits. Round 4 added the Python reference of `ct_minmax` to that rewrite (R4-2).

### Statements

- **R3-13.** The primer said that a `select` becomes a branch on targets without conditional moves, which is too general for this corpus: clang 15.0.6 and 17.0.6 build `ct_sel_and_or` without a branch on the Cortex-M0+ at every level (RQ2 row <!--c:rq2_row_ct_sel_and_or_m0plus-->0 0 5 5<!--/c-->). The primer now gives the RQ2 row of that function. Round 4 found that the general sentence had stayed (R4-7).
- **R3-14.** The primer counted the x86 cmov conversion among passes that act before instruction selection. It works on the conditional moves that instruction selection makes (S4 Figure 5). The `asm volatile` check of R2-18 was not part of the repository. It is now the RQ3 variant `asm_volatile_barrier`, with <!--c:rq3_cells_per_variant-->800<!--/c--> more cells.
- **R3-15.** The README and the background notes did not say that S4 tested the S3 set with BearSSL on six platforms and reports its own extension for x86-64 and for its platforms other than RISC-V (Section 7.3, wording corrected in round 5), and the background notes said that S4 does not cover microcontroller profiles, where S4 only names none. Both are corrected.
- **R3-16.** S1 tests each library at its latest release or stable version as of March 2023 (Section 4.2), not at "commits from March 2023". S2 checks variable-time instructions in Section 3.1, not in Sections 3 and 4. Both are corrected.
- **R3-17.** The primer described the D1 inputs as 24 random values. There are twelve random values, each followed by a copy with one bit flipped, and three runs with equal buffers for each pair of buffers that a function compares. The primer and the README now say so. Round 4 made both descriptions exact (R4-13).
- **R3-18.** The README stated that every Cortex-M0+ cell that branches has IT-block instructions on the Cortex-M4 and the Cortex-M33, but `docs/results/rq2.md` did not show the count. It does now.
- **R3-19.** The comment of `ct_ghash_halve` named a CVE that no source of this repository gives, and BearSSL and RFC 7748 were missing from [sources.md](sources.md). The CVE is removed, and both sources are listed. The README said that the check of the real invocation covers the target CPU on every profile. RISC-V cells name no CPU, and the README now says what the check covers on each architecture.
- **R3-20.** Smaller corrections: the heading of `docs/results/rq1.md`, which now covers E11 to E13 as well, the command of claims row 34, the spelling "artefact", and the description of the assembly controls.

### Effect on the results

All three matrices were run again with harness 0.3.0. In every cell that existed before, the object code and the D1, D2 consistency, D3 and validity verdicts are unchanged. The <!--c:rq1_cells_E13-->8<!--/c--> cells of E13 were replaced by cells with `-fno-vectorize`, and RQ3 gained the <!--c:rq3_cells_per_variant-->800<!--/c--> cells of the `asm volatile` barrier, whose verdicts are those of the empty asm barrier in all <!--c:rq3_same_verdict_asm_barrier_asm_volatile_barrier-->800<!--/c--> cells.

## Round 4 (11 Dec 2026)

Round 4 reported no published verdict or number as wrong. It found a check that could not fail for five README numbers, a D3 rule that held only for cells without a report, a Python reference and three corpus rows that did not disclose the code they follow, pins that left out parts of Valgrind, numbers without markers, and one general statement that had survived round 3.

### Checks and harness

- **R4-1.** D3 read Memcheck's exit status only in a cell without a report, so a cell with a report on the secret and an error of another kind, such as an invalid read, stayed valid. D3 now reads Memcheck's errors as XML and sorts them by kind, and an error of any other kind makes the cell invalid, also when the cell has a report. Self-test `d3_other_errors` builds such cells, and planted fault P22 shows that the self-test fails when D3 ignores the other error. <!--c:rq1_d3_errors-->0<!--/c--> cells of RQ1 end in a D3 error.
- **R4-2.** The Python reference of `ct_minmax` still repeated the HAETAE arithmetic that R3-11 removed from the C file. It now returns the smaller and the larger value, which is also an independent check. The rewrite of R3-12 covers this file too.
- **R4-3.** The pins named in the README did not cover the Valgrind that D3 runs: D3 ran the first `valgrind` on the search path, and the launcher, the preload objects and the default suppressions were not pinned, while the driver found `memcheck.h` through the compiler's search order. D3 now runs the pinned wrapper `/usr/bin/valgrind` by its path, which starts the pinned launcher `valgrind.bin`, includes the pinned header by its path and checks the version that Valgrind reports. The launcher, its Debian wrapper, the two preload objects and the default suppressions are pinned. The driver around the function still uses the system C library and linker, which the README and `ctmcu/native.py` now state.
- **R4-4.** `make check` read markers with lowercase keys only, so the five README numbers of E9, E12 and E13 were never checked. Keys may now hold capitals, and an opening comment that does not start a complete marker fails the check. The example of a marker in `docs/claims.md` is described in words, so that it is not read as a marker.
- **R4-5.** `docs/claims.md`, this page and the primer repeated numbers from the cell logs without markers. They carry markers now, and the primer's worked example names the extra instruction instead of counting instructions.
- **R4-6.** Error records of a failed cell had no harness version, so the gates would have counted them as cells of an older harness. They have one now. The D3 Valgrind version and the list of other errors are compared between two runs and in CI, and `docs/results/rq1.md` reports the count of cells with another error (since round 7 the count of cells that end in a D3 error, R7-12).

### Statements

- **R4-7.** The primer still said that a `select` that survives to instruction selection becomes a branch. With clang 15.0.6 at `-O2` the last IR before instruction selection holds `select i1 %5, i32 0, i32 %1` for `ct_sel_and_or`, and the Cortex-M0+ code has no branch. The primer now says "can become" and shows this case.
- **R4-8.** [sources.md](sources.md) said that `ct_add128` and `ct_ghash_halve` were written from S1's description. S1 prints the Botan code in Figures 7 and 6(a), and both functions use the same expressions. Figure 5(a) prints the select of `cmovznz4` that `ct_cmovznz_u64` uses. The rows now name the figures and the licences, CC BY 4.0 for S1 and BSD-2-Clause for Botan. The row of `ct_minmax` now says that its arithmetic is that of the HAETAE code and of djbsort, written with its own names, and that their licences were not checked (completed in round 5, R5-1).
- **R4-9.** The primer cited S1 Section 4.2 for what S1 measures. The scope is stated in Section 3.
- **R4-10.** The README said that S5 reports the branch on x86-64. S5 says x86, and S4 Section 2 places the case on x86-64. Both are now cited. The README and the claims table now also say that E9 leaves out `-fno-unroll-loops`, which S3 uses for its toy examples and E4 includes (S3 names no flag, only that unrolling was disabled, made exact in round 6, R6-6).
- **R4-11.** D3 counted "Use of uninitialised value" reports as a secret used as an address. Memcheck gives the same report for the target of an indirect jump, as a short test with a jump through a conditional move showed. The count is now named `value`, and the README and the primer say "an address or a jump target".
- **R4-12.** The README and the matrix code said that `make matrix` runs only missing cells. Since harness 0.3.0 it also runs again the cells of another harness version and drops cells that are no longer specified. Both say so now.
- **R4-13.** The README left out the D1 runs with equal secrets, and the primer said that they cover pairs of buffers that a function compares. The pairs are declared per function (`equal_pairs`) and include scalars and pairs that a function does not compare. Both descriptions are now exact, and round 5 added to the README that a secret with a restricted range gets a new value instead of a flipped bit (made exact in round 6, R6-6).
- **R4-14.** Smaller corrections: the prose check did not flag "artifact", the comment of `config/toolchains.json` said that every build uses the disassembler, the docstring and message of the gate 0 pin check left out the headers and Valgrind, R1-2 gave the cell count of today for a check of round 1, the note of `ctl_it_return` said that its expectation came before the control, which the history cannot show, and `ctmcu/static.py` did not say that D2 trusts the compiler's mapping symbols for literal pools.

### Effect on the results

All three matrices were run again with harness 0.4.0. In every cell, the object code and the D1, D2 consistency, D3 and validity verdicts are unchanged, and so are the D3 reports, now read from Memcheck's XML output. <!--c:rq1_d3_errors-->0<!--/c--> cells end in a D3 error.

## Round 5 (11 Dec 2026)

Round 5 reported no wrong verdict and no wrong table value. Each reviewer found one material gap in the records: licences of quoted code that the corpus table did not give, and counts from the cell logs without markers. It also found statements that claimed more than S4 or cited the wrong S1 section (R5-13, R5-15) and a run range that did not hold for the controls (R5-11).

### Records

- **R5-1.** The rows of [sources.md](sources.md) for code that S4 prints gave only the licence of the paper, not that of the code. They now give it: Libgcrypt code under LGPL-2.1-or-later, its Kyber files also under CC0 OR Apache-2.0, and PQClean ML-DSA in the public domain (CC0). `ct_csubq` is the whole `csubq` of the earlier Kyber reference code, which the row and the comment of the function now name. The row of `ct_table_scan` names S3 Figure 3(a), with S3's licence (CC BY-NC-SA 4.0) and BearSSL's (MIT). djbsort is in the public domain, and HAETAE's licence was not found.
- **R5-2.** This page still held counts from the cell logs without markers: the GlobalISel fallback cells of `invntt` (R1-3), the cells of E12 and E13 and the RQ2 row of R3-13. They carry markers now, with a new key for the fallback count.

### Checks and harness

- **R5-3.** D3 ran Valgrind with the caller's environment and working directory, so `VALGRIND_OPTS` or a `.valgrindrc` could change its options: a suppression in `VALGRIND_OPTS` made the positive control clean. D3 now runs Valgrind in the work directory with only PATH and HOME set and fails if the XML shows other options than those it passed.
- **R5-4.** A cell with a report on the secret stayed flagged and valid after a fatal signal, and wrong outputs of the native run did not make a cell invalid. Both make the cell an error or invalid now, and so does an exit status that does not match the errors. Two runs and CI also compare the exit status, the output check and the fatal signal. The self-test `d3_other_errors` has a case that stops on an undefined instruction after a branch on the secret, and planted fault P23 shows that it catches a D3 that ignores this.
- **R5-5.** The marker check missed mistyped markers, such as an opening with a space or a capital, or a closing without an opening. Both now fail, with unit tests.
- **R5-6.** Seven markers sat inside code spans, where GitHub shows them as text. They now sit around the code spans, and the check reads a value shown as code.
- **R5-7.** D3 kept "Use of uninitialised value of size" without the size, and "Conditional jump or move depends on uninitialised value" without its last characters. It now keeps Memcheck's message as given.
- **R5-8.** "Use of uninitialised value" for the target of an indirect jump rested on a test outside the repository. The x86-64 control `ctl_secret_indirect_jump` jumps through a target that a conditional move on the secret chooses. It must be flagged by D1, with the indirect jump on D2's list, and by D3, with at least one value report.
- **R5-9.** The test of the `ct_minmax` reference compared min and max with min and max. It now checks that the reference reads 32-bit words given as unsigned as signed values.
- **R5-10.** `scripts/ctm.py disasm` failed for the Kyber function, so claims row 19 named no working command. It now takes `--code` and `--extra`, and row 19 gives the command.

### Statements

- **R5-11.** The README said that D1 runs "each linked function" 27 to 54 times. Six of the controls of that round ran 26 times and `ctl_public_branch` 29 times, and the range came from RQ2 only (corrected in round 6). The README now speaks of the cells of the three matrices, and the range comes from all three logs (<!--c:runs_min-->27<!--/c--> to <!--c:runs_max-->54<!--/c-->).
- **R5-12.** The README and the claims table did not say that a secret with a restricted range gets a new random value instead of a flipped bit, and the docstring of `ctmcu/inputs.py` counted the bit flips and equal pairs among the extremes. All three are corrected. Round 6 made the first two exact: the new value is drawn again from the range and can equal the first (R6-6).
- **R5-13.** The README said that S4 tested both flag sets on six platforms. S4 tests the S3 set on six platforms and reports its extension for x86-64 and for its platforms other than RISC-V (Section 7.3). The README, the claims table and R3-15 now say so.
- **R5-14.** Some zeros from the logs had no marker: the Cortex-M4 and Cortex-M33 cells of the pre-fix Kyber code and of every RQ3 variant. They carry markers now.
- **R5-15.** The background notes cited S1 Section 4.2 for what S1 measures, where the scope is in Section 3, and named `fiat_p256_point_add` for Section 6.4, which names it only in Appendix A.3.3. Both are corrected.
- **R5-16.** Smaller corrections: the README now lists E2 among the reproduced expectations and says that the D3 driver is not pinned, the pins are described as those of every cell build and the top-level headers, R3-7 and R4-3 are worded exactly, the note of `ctl_it_select` and the comment of `config/expected_controls.json` say what the history shows, and [sources.md](sources.md) marks the S2 artefact as not opened and names the sections and figures taken from S1 and S3.

### Found while fixing

- The gate 6 check that every README key is named in [claims.md](claims.md) read only keys that start with `rq` or `primer`, so it failed on the new keys `runs_min` and `runs_max` although claims row 41 names them. It now reads every key that the table names.

### Effect on the results

All three matrices were run again with harness 0.5.0. In every cell, the object code and the D1, D2 consistency, D3 and validity verdicts are unchanged. The D3 reports of the <!--c:rq1_d3_flagged_cells-->36<!--/c--> flagged RQ1 cells now carry Memcheck's full messages. <!--c:rq1_d3_fatal_cells-->0<!--/c--> cells ended on a fatal signal.

## Round 6 (11 Dec 2026)

Round 6 reported no wrong verdict and no wrong table value. Its material findings were counts on this page still without markers, a licence given without a source that states it, two statements of round 5 that were wrong, sentences that claimed more than S4 and S11 (R6-5, R6-9), a gate 1 check that passed on any error (R6-7) and rules of D3 without a test (R6-8).

### Records and statements

- **R6-1.** This page still held counts that describe the current logs without markers: the asm barrier cells of R2-18, the kept D3 reports of R3-1, the cells of `ct_minmax` in R3-11, and two zeros in words in R4-1 and in the effect of round 5. They carry markers now, with new keys, and the introduction says which counts are historical.
- **R6-2.** [sources.md](sources.md) gave the earlier Kyber `csubq` as public domain in PQClean, but the page it cites shows no licence. The table now says that the licence of that copy was not checked, and the list below the table names the licence of the Kyber code at the pinned commits.
- **R6-3.** R5-11 said that the controls run 26 times. Six of the controls of that round did, and `ctl_public_branch` ran 29 times. R5-11 is corrected.
- **R6-4.** The introduction of round 5 said that it found no wrong statement about a paper, while R5-13 and R5-15 correct such statements. It is corrected.
- **R6-5.** The background notes still said that S4 evaluates the flag sets on its six platforms, which R5-13 had corrected in the README. They now say that S4 tests the S3 set on six platforms and reports its extension for x86-64 and for its platforms other than RISC-V.
- **R6-6.** Smaller corrections: a secret with a restricted range gets a value drawn again from its range, which can equal the first, S3 names no flag for disabling loop unrolling, the background notes give S1's result for `cmovznz4` on MIPS and armv7 (corrected in round 7, R7-9), R3-11 and R4-8 point to the rounds that completed them, the README lists the checks of `-fno-vectorize` and `-fno-unroll-loops`, the expected verdicts are described as committed before the detectors were committed (completed in round 7, R7-10), [sources.md](sources.md) gives the URLs of the Botan licence and of the two compiler facts (the second added in round 7, R7-12) and the S4 ePrint entry says that its metadata was updated on 29 Oct 2026, and the primer's title speaks of the detectors, not of two.

### Checks and code

- **R6-7.** Gate 1 counted a planted fault as caught when its check ended with any error, also a misspelt check name, and accepted ten or more self-test lines. It now requires the predicted check to exist and to fail with a detection message, and the self-test run to list exactly the checks of `ctmcu/selftest.py` (round 7 gave gate 1 its own list, R7-5).
- **R6-8.** The clean environment of D3, its check of the options and the rule that wrong native outputs make a cell invalid had no test. The self-test `d3_clean_environment` puts a suppression of the conditional jump reports and of the value reports of size 8 into `VALGRIND_OPTS` and requires the branch on the secret to stay flagged, and `d3_wrong_outputs` requires a cell with wrong outputs under Memcheck to be invalid. Planted faults P24 and P25 show that both fail when the rule or the clean environment is switched off. The check of the options got a test of its own only in round 7 (R7-3). The description of P22 now matches what it does.
- **R6-9.** The text of D3 credited S11 with the message "Use of uninitialised value of size N" and with the case of a jump target, which S11 does not show. The README, the primer and `ctmcu/native.py` now credit the controls. The new x86-64 control `ctl_secret_load` loads from an address chosen by the secret: D1 and D2 must see nothing, and D3 must flag it with a value report. `ctmcu/native.py` also notes that Memcheck reports each undefined value once (made exact in round 8: Memcheck tries to avoid reporting it again, R8-8) and that it may place a report at the call in the caller.
- **R6-10.** The usage lines named `python3`, which lacks the packages, and the self-test docstring gave a command that fails. They now name `.venv/bin/python -I scripts/ctm.py`. `scripts/ctm.py disasm` without `--code` for the Kyber function now says which option it needs.

### Still open

- R3-12: the commits before the fixes of R1-2, R3-11 and R4-2 still hold the earlier forms of `ct_cmovznz_u64`, `ct_minmax` and its reference. The public repository receives only the rewritten history.

### Effect on the results

The harness version is unchanged, and so is every cell log. The self-tests are now 16 and the planted faults 25.

## Round 7 (11 Dec 2026)

Round 7 reported no wrong verdict and no wrong table value. Its material findings were checks that could pass for the wrong reason or had no test of their own (the evaluation of E2, the list of self-tests that gate 1 expects, the planted faults P14 to P16, the check of the options that Valgrind ran with, the rule that a D3 error makes a cell invalid), a GlobalISel rule that left out the functions a cell reaches through calls, a sentence of round 6 that misstated S1 (R7-9) and a sentence about the expected verdicts that round 6 had corrected elsewhere but not in the RQ1 results (R7-10).

### Checks and harness

- **R7-1.** E2 follows the remark of S5 that the branch is in the binary while the vectorised path runs. Its evaluation required only that D2 lists a conditional branch, which a cell whose listed branches all run would also meet. The evaluation now requires in every cell at least one listed conditional branch that no D1 run executes, and the table of [results/rq1.md](results/rq1.md) states this. The expectation in `config/expected_cases.json` is unchanged, and E2 still reproduces.
- **R7-2.** A cell was invalid when the function under test fell back from GlobalISel to SelectionDAG, but not when a function that it reaches through its listed calls fell back, although the code of that function did not come from GlobalISel either. The rule in `ctmcu/cell.py` now covers those functions too.
- **R7-3.** The check of the options that Valgrind ran with (R5-3) had no test of its own: the self-test `d3_clean_environment` used only `VALGRIND_OPTS`, which the clean environment already keeps out. It now also writes the suppression into a `.valgrindrc` in the work directory, which the clean environment does not keep out, and requires D3 to refuse the run. Planted fault P26 switches off only the options check and must fail the self-test. `ctmcu/native.py` said that no `.valgrindrc` applies, and now says which one the options check rejects.
- **R7-4.** The rule that a D3 error makes a cell invalid had no planted fault. P27 keeps such a cell valid, and the self-test `d3_other_errors` now requires each of its error cases to make the cell invalid.
- **R7-5.** Gate 1 took the list of expected self-tests from `ctmcu/selftest.py`, so a self-test removed there would have left the gate as well. Gate 1 now holds its own list of the 16 self-tests.
- **R7-6.** Gates 2 to 4 counted P14, P15 and P16 as caught when the recompute check failed for any reason. Each now requires the message of the table or the claim that the fault changes.
- **R7-7.** `scripts/ctm.py disasm` read an option at the end of the command without a value as an argument, a misspelt function, profile, compiler, variant or code name ended in a traceback, and a level such as `-O9` was passed to clang, which builds it as `-O3`. It now prints the usage or names the unknown argument.
- **R7-8.** The workflow named its two actions by tags that can move (`v4`, `v5`). They are now pinned to the commits of the releases v4.4.0 and v5.6.0, and [sources.md](sources.md) records them with their licence.

### Statements

- **R7-9.** R6-6 added to the background notes that S1 reports branches in `cmovznz4` on MIPS and armv7 with LLVM 14 and 15 at -Os and -Oz. There S1 Section 6.1 and Figure 5 show an address computed from the condition, a secret-dependent memory access. The branches are on RISC-V and x86-i386, with LLVM 13 to 15 at every level except -O0. The notes now say so.
- **R7-10.** [results/rq1.md](results/rq1.md) still said that E1 to E8 were written before any detector ran, which the history cannot show, and the comment of `config/expected_controls.json` said the same of the first three controls. R6-6 had corrected this wording in the README, the claims table and `config/expected_cases.json`. Both now say what the history shows: the expectations were committed before the detectors were committed, and E9 and E10 before their cells were added.
- **R7-11.** The RQ1 results and `ctmcu/native.py` said that Memcheck reports each place once per call stack, without a source, and S11 does not state it. The rule is Valgrind's: it shows a repeated error once and compares only the top four frames of the call stack. S11 now includes the two sections of the core manual that say so (2.4 and 2.7.3), and both texts cite them.
- **R7-12.** Smaller corrections: claims row 42 named the function `valid`, which is `validity`, R6-8 called the suppression one of every report where it covers the conditional jump reports and the value reports of size 8, R4-1 and the effect of round 4 described the count `rq1_d3_errors` as cells with an error of another kind where it counts every cell that ends in a D3 error, the primer counted a fatal signal and the exit status among Memcheck's errors, the entry of S11 left out the rule of its section 4.5.1 that `ctmcu/native.py` cites, the usage lines of `scripts/primer_listing.py` name `.venv/bin/python`, the README and the claims table now count 27 planted faults and name a wrong output of the native run among the causes of an invalid cell, the entry of the Clang 23.1.0 release notes in [sources.md](sources.md) now gives its URL and date, R6-2 says that the licence of the Kyber code is in the list below the table, the introduction says that markers also sit in entries of earlier rounds, R2-8 and R2-10, R4-13 and R5-12 point to the rounds that corrected them, the introduction of round 6 now also names R6-5, R6-7 and R6-9, and the Libgcrypt commit is cited in the view that shows the licence lines.

### Effect on the results

All three matrices were run again with harness 0.6.0. In every cell, the object code, the D1, D2 consistency, D3 and validity verdicts, the D3 reports and the GlobalISel fallback field are unchanged. No cell reaches a function that fell back. The self-tests are still 16, and the planted faults are now 27.

## Round 8 (11 Dec 2026)

Round 8 reported no wrong verdict and no wrong table value. Its material findings were two rules that no test failed on when they were removed, the exit status rule of D3 (R8-1) and the rule of round 7 for a GlobalISel fallback in a called function (R8-2), and a licence missing from the corpus table (R8-6).

### Checks and harness

- **R8-1.** D3 makes a cell an error when Valgrind's exit status does not match the errors, but no test showed it: P23 switches off the exit status and the fatal signal together, and its only case, which stops on an undefined instruction, has both. The self-test `d3_other_errors` now has a function that ends the program with status 3, with no report and no fatal signal, which must give a D3 error. Planted fault P28 ignores only the exit status and fails this case. A fault that ignores only the fatal signal cannot be caught: a fatal signal also ends Valgrind on that signal, and that exit status never matches the errors. `ctmcu/native.py` now says so.
- **R8-2.** The rule of R7-2 had no test: the self-test `globalisel_fallback_seen` read the fallback reports but never built a cell. It now also builds a small file for RV64 with `-fglobal-isel` and clang 18.1.3, in which the function under test calls a function with an asm statement that falls back to SelectionDAG, and requires the cell to be invalid. Planted fault P29 leaves the called functions out of the rule and fails the self-test.
- **R8-3.** The unit test of R7-1 did not fail when the evaluation of E2 accepted an unexecuted branch in some cell instead of every cell, or counted an unexecuted call as a branch. Two more cases in `tests/test_recompute_more.py` fail on both changes.
- **R8-4.** The compilers, the linker and the disassembler ran with the caller's environment: with CPATH set, clang took `stdint.h` from that folder even with `-ffreestanding`, and the recorded invocation leaves out paths. They now run with only PATH set (`tool_env` in `ctmcu/toolchains.py`). The self-test `smoke_flags` sets CPATH to a folder whose `stdint.h` stops any build and requires the same object code, and planted fault P30 gives the tools the caller's environment and fails it. The README now says that paths are not recorded and that the tools run with only PATH set.
- **R8-5.** `scripts/ctm.py disasm` showed the code of an extra option that changes the cell, such as `--extra -O0` for a cell at `-O2`, and a control written for other profiles ended in a traceback. A cell whose real invocation does not pass its check is now refused, and a cell that cannot be built gives a message.

### Records and statements

- **R8-6.** The row of `ct_cmovznz_u64` in [sources.md](sources.md) gave the licence of S1, which prints `cmovznz4`, and of karamel, but not of HACL\* itself. The README of HACL\* states Apache 2.0 for its code and MIT as well for its generated C code. The row and a new entry below the table give it.
- **R8-7.** The README named the compilers and levels of the pre-fix extension in words that no check read, and said that the Cortex-M4 and the Cortex-M33 use IT-block instructions "instead" of the branch, while the key counts cells that contain such instructions. The levels and compilers now carry markers with new keys, and the sentence says that those cells do not branch and contain IT-block instructions.
- **R8-8.** Smaller corrections: R1-3, R4-6, R4-10, R6-7, R6-8 and R6-9 point to the rounds that changed them, R6-8 and R7-12 describe the suppression of the self-test as one of conditional jump reports and of value reports of size 8, the introductions of rounds 6 and 7 also name R6-8 and R7-4, R7-12 says what round 7 added to the introduction of round 6, the RQ1 results cite the sections of the core manual as R7-11 says and note that the evaluation of E2 was made stricter in round 7, `ctmcu/native.py` says that Memcheck tries to avoid reporting a value again after a report (S11 section 4.5.1), the docstring of `validity` and the label of the gate 3 check include the called functions, and [sources.md](sources.md) gives the licence of the S1 print of the select, spells the Libgcrypt licence as its headers do, gives the URLs of the two action READMEs and the date on which the pull request and the blog post were read.

### Found while fixing

- **R8-9.** More rules had no test that fails when they are removed: the rule that keeps the RQ1 results in `private/` when a post-fix cell is not clean in D1 or is flagged by D3, the choice of the cells that `make matrix` runs again and keeps, each rule of the check of the real invocation other than the target features, the pin check, and the check of the version that Valgrind reports. `tests/test_matrix.py` and two new tests in `tests/test_harness.py` now fail when one of the first four is removed, and `d3_clean_environment` runs D3 against another pinned version, which must be refused. Planted fault P31 switches the version check off and fails that self-test.

### Effect on the results

All three matrices were run again with harness 0.7.0. Every field of every cell is the same as with harness 0.6.0, apart from the harness version. The self-tests are still 16, and the planted faults are now 31.

## Round 9 (11 Dec 2026)

Round 9 reported no wrong verdict and no wrong table value. Its material findings were a bug in the RV32IMC instruction check that let `lr.w` and `sc.w` pass (R9-1), rules that no test failed on when they were removed or changed (R9-2 to R9-6), a check of the instruction set that left out the called functions (R9-7), a claims row that gave values from the logs in words without markers (R9-8) and a licence statement without its source (R9-9).

### Checks and harness

- **R9-1.** The RV32IMC instruction check stripped the suffix `.w` from every mnemonic, as the Arm checks need, so `lr.w` and `sc.w` no longer matched the forbidden prefixes `lr.` and `sc.`. An RV32IMC function with these two instructions passed D2 and was valid. The check now reads the mnemonic as Capstone gives it, and a unit test with assembled bytes requires `lr.w`, `sc.w`, `amoadd.w` and `c.flw` to be flagged on RV32IMC and `ldr.w` and `cbz` on the Cortex-M0+. No cell changes, because the check of the real invocation keeps the A and F extensions out of the compiled code.
- **R9-2.** Two runs of a matrix were compared on twenty fields only, and the comparison had no test. Fields that published numbers come from, such as the count of IT-block instructions, the code size and the number of runs, could change without a gate noticing. The gates and CI now compare every field of every cell (`record_differences` in `ctmcu/matrix.py`), and a unit test changes single fields and a whole cell.
- **R9-3.** No test failed when one of the D1 clauses of the validity rule was removed: wrong outputs, a D1 error or no checked output. A unit test now breaks each clause of the rule in turn, and gates 2 to 4 also read these fields themselves, not only `valid`.
- **R9-4.** Some tests of round 8 were narrower than the rules they were said to guard. The tests of the matrix choice tested the two helpers but not `matrix.run`, and gate 2 did not compare the cells of the RQ2 log with the matrix, so a stale cell passed. A test now runs `matrix.run` with a stand-in for the cell work, and gates 2 to 4 require the cells of each log to be exactly those of the matrix. The test of the invocation check now covers every forbidden option, and a new test and gate 0 require the pin check to cover every file and header set that `config/toolchains.json` pins.
- **R9-5.** The consistency rule for a divergence inside a called function requires a conditional or indirect branch there, but no test failed when that requirement was removed. The unit test now has divergences at a call, a jump and an instruction that is not a branch.
- **R9-6.** No test failed when the D1 runs with declared pairs of equal secrets were removed, because the structured extremes already make such pairs equal, or when the copy with one bit flipped was the unchanged value. Two unit tests now check the order of the runs: each random run is followed by a copy with exactly one bit of one secret flipped, in the functions whose secrets have no restricted range, and each declared pair gets three runs of its own after the random runs.
- **R9-7.** D2 checked the instruction set and the decoded bytes of the function under test only, not of the functions that it calls. It now checks both (`callee_isa_problems` in `ctmcu/static.py`). The self-test `isa_m0plus` builds a caller with ARMv6-M instructions that calls a function with an IT block, and planted fault P32 leaves the called functions out and fails it.

### Records and statements

- **R9-8.** Claims row 21 gave the levels and compilers of the pre-fix extension in words that no check read, which R8-7 had fixed in the README only. The row now carries the markers, and so do the zeros in words of rows 5, 8, 29 and 32 and of the README sentences on the flag sets and the barriers. The README now names the compilers instead of saying "all 4", which no check compared with the matrix.
- **R9-9.** [sources.md](sources.md) said that the Unicorn README states GPLv2, without a URL or a date. The entry now gives both, with the GPL statement of the README and the GPL-2.0 of the repository page. Round 10 put the GPLv2 statement of the README back, which this round had left out (R10-4).
- **R9-10.** The limitation that D1 and D2 see control flow only applies in the corpus: with clang 18.1.3 on the Cortex-M4 and the Cortex-M33, `ct_cmovznz_u64` chooses the address of `x` or `y` with an IT block at every level and loads through it, a secret-dependent address like the one that S1 Section 6.1 reports for `cmovznz4` on armv7 and MIPS. The README and claims row 44 now say so.
- **R9-11.** Smaller corrections: R1-3 gives the count of `-fglobal-isel` cells with markers, the primer, `ctmcu/native.py`, the comment of `ctl_cmov_select` and R3-3 credit the rule that Memcheck computes the definedness of a result from its operands without a report to S11 section 4.5.1 instead of the control, which can show only that no report comes (corrected in round 10: S11 states that rule for most low-level operations and does not cover conditional moves, R10-1), the docstring of `it_values` no longer says "instead", `tests/test_matrix.py` and R8-9 state the release rule as the code applies it (the README too since round 10, R10-4), and the README says that two runs give the same record in every field and that the gates take about twenty-five minutes.

### Effect on the results

All three matrices were run again with harness 0.8.0. Every field of every cell is the same as with harness 0.7.0, apart from the harness version. The self-tests are still 16, the planted faults are now 32, and the unit tests 90.

## Round 10 (11 Dec 2026)

Round 10 reported no wrong verdict and no wrong table value. Its material findings were a source cited for more than it says (R10-1), the record of that source (R10-2), a claims row that misread one level of a disassembly (R10-3), and rules that no test failed on when they were changed: the way from the detectors to the verdict of a cell (R10-5), the list of forbidden compiler options (R10-6), the fields in which two runs may differ (R10-7) and the atomic and floating point rule of RV32IMC (R10-8).

### Statements

- **R10-1.** Round 9 credited S11 section 4.5.1 with the reason why a conditional move on the secret gives no report. S11 says that most low-level operations, such as adds, compute the definedness of their result without a report, and does not cover conditional moves. The fact rests on the control `ctl_cmov_select` with Valgrind 3.22.0 alone. The primer, `ctmcu/native.py`, the comment and the note of the control, R3-3 and R9-11 now say so.
- **R10-2.** The entry of S11 in [sources.md](sources.md) did not list the rule of section 4.5.1 that four places cited. It now gives it with the word "most", and says that the chapter does not cover conditional moves.
- **R10-3.** Claims row 44 said that an `it eq` comes before the load at each level. At `-O3` it is `it ne`. The row now says so.
- **R10-4.** Smaller corrections: [sources.md](sources.md) gives the GPLv2 statement of the Unicorn README again, which R9-9 had left out, the README, `scripts/ctm.py` and the Makefile state the release rule of RQ1 as the code applies it (every post-fix cell clean in D1 and not flagged by D3), the README, [sources.md](sources.md) and `config/toolchains.json` name the Debian wrapper `/usr/bin/valgrind` among the pinned Valgrind files, the comments of `ctmcu/cell.py` and `scripts/gate_checks.py` point to the background notes for the flag spellings, the comment of the Thumb test bytes gives the address as disassembled, claims row 40 names the test of R9-4, the introduction of round 9 names R9-7, R9-3 says that the test breaks each clause, R9-6 says which functions the test of the bit flips covers, and the README sentences with "the most", "the fewest" and "about half" carry markers for the compilers by name and for the share that the barriers remove.

### Checks and harness

- **R10-5.** The tests of round 9 checked the instruction set, the decoding and D3 outside the path that turns the detectors into the verdict of a cell. Removing the instruction set problems from a cell, or the D3 fields from its validity, or the undecoded bytes of a called function, failed no test. The self-tests `isa_m0plus`, `undecodable_code` and `globalisel_fallback_seen` now judge their cases with `cell.evaluate` and `validity`, with a called function that holds an undecodable instruction and a function under test that falls back from GlobalISel itself. `cell.run` now merges D3 with `add_d3` and builds the record with `finish`, and `d3_other_errors` and `d3_wrong_outputs` use both. Gate 3 also reads a D3 error itself.
- **R10-6.** The test of the forbidden compiler options read the list from the code that it tested, so an empty list passed. The options are now written out in the test, and the test also fixes the one `-mllvm` option that the check lets pass unasked.
- **R10-7.** The test of the comparison of two runs changed three fields only, so a list of fields that may differ could grow without a failing test. The test now requires that list to be empty and changes every field of a logged record in turn.
- **R10-8.** The RV32IMC rule had test bytes for one floating point instruction only, and the check of the real invocation was tested with the Zicond feature only. The test bytes now hold `c.flw`, `fadd.s`, `c.fsw`, `fmv.w.x` and `c.fld`, and the invocation test requires the A, F, D, Zaamo, Zalrsc and Zicond features to be refused on RV32IMC, and strict alignment to be required and an FPU feature to be refused on every Arm profile. The instruction set test also requires `cbnz` to be refused on the Cortex-M0+.
- **R10-9.** Smaller additions: a test that a secret with a restricted range gets a value drawn again from its range, a test that the listing in the primer is the one in `docs/primer-listings.txt`, a test that D2 classifies the conditional branches, indirect jumps and calls of assembled bytes for RV32IMC, x86-64 and the Cortex-M4 (completed in round 11, R11-1), and usage messages instead of tracebacks for `scripts/ctm.py compare` and `matrix` with missing values.

### Effect on the results

The harness version stays 0.8.0: no change of this round alters a cell. The gates run every matrix again and compare every field with the logs. The self-tests are still 16, the planted faults 32, and the unit tests are now 94.

## Round 11 (11 Dec 2026)

Round 11 reported no wrong verdict and no wrong table value. Its material findings were a description of a test that claimed more than the test held (R11-1), and checks that no test failed on when they were removed or that passed for the wrong reason (R11-3 to R11-8).

### Statements

- **R11-1.** R10-9 said that the new test covers every kind of conditional branch, indirect jump and call. Its bytes had no direct call on RV32IMC or the Cortex-M4, no `tbh`, no branch inside an IT block, no `c.jal`, `c.jalr` or `c.jr` with a register other than `ra`, and no tail call. Removing the handling of any of these failed no test. The test now has bytes for each of them, also a tail call on x86-64, and R10-9 says what the test covers.
- **R11-2.** Smaller corrections: the docstring of `release_cases` states the rule as the code applies it, R10-8 says that the instruction set test covers `cbnz`, R1-16 points to R9-1, claims row 40 names the gate 0 check once, the layout in the README names the tests of the matrix runs and of the primer listing, and [sources.md](sources.md) gives the licences of the system C library and linker that the D3 driver uses.

### Checks and harness

- **R11-3.** The D1 output check of output and in-out buffers had no test: the only test of `_compare` used a function with input buffers only. A unit test now gives an output buffer and an in-out buffer one wrong element each.
- **R11-4.** A cell in which some D1 runs fault and the others agree was judged valid when the check of faulting runs was removed, and the gates read only the D1 verdict and whether any output was checked. The self-test `controls_outputs` now runs a function that stops on an undefined instruction when the secret bit is set and requires a D1 error and an invalid cell, and gates 2 to 4 require no faulting run and a checked output in every run.
- **R11-5.** The D3 check of output buffers had no test: `d3_wrong_outputs` covered a wrong return value only. It now also runs a function that writes a wrong value into its output buffer.
- **R11-6.** The self-tests of round 10 merged D3 and judged the cell with the same functions as `cell.run`, but no test went through `cell.run` itself, so judging a cell before merging D3 failed nothing. A unit test now runs `cell.run` with stand-ins for the build, D1 and D3 and requires the verdict to include D3.
- **R11-7.** The test of R10-7 used an RQ1 record without D3 fields and never removed a field, so leaving out the D3 fields, or reading only the fields of the second record, passed. It now also uses an x86-64 record and removes every field in turn, and a field that one record lacks now counts as a difference.
- **R11-8.** `undecodable_code` passed for the wrong reason: both of its functions executed the undecodable instruction, so D1 faulted and the cells were invalid whatever D2 found. The instruction now sits on a path that no run takes, and the self-test requires D1 and the outputs to be fine before it requires the cells to be invalid.
- **R11-9.** Smaller additions: the test of the redraw requires several values, `scripts/ctm.py disasm` refuses defines and include paths in `--extra` and prints a compiler error instead of a traceback, and a unit test ties the fixed paths of the linker, the disassembler and the D3 driver compiler to `config/toolchains.json`. Two minor findings were left as they are: the evaluation of E2 asks for one conditional branch that no run executes, and the table gives the counts (9 to 16 per cell), and the RQ3 summary per function uses the weakest barrier, which gives the same result as each barrier because the three remove the same violations in every function.

### Effect on the results

The harness version stays 0.8.0: no change of this round alters a cell. The gates run every matrix again and compare every field with the logs. The self-tests are still 16, the planted faults 32, and the unit tests are now 97.

