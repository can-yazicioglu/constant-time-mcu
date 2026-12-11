# Review rounds

After the documentation was written, the repository went through review rounds. Each round read only the repository, without the history of the build. Round 1 looked for bugs, wrong verdicts, untested paths and breaches of the conduct rules (detection only, no attack code, no contact, third-party code fetched and never committed). Round 2 checked every sentence of the README, the primer and the background notes against the evidence in this repository and against the papers. Round 3 repeated both kinds of review on the fixed repository. Every finding and its fix are listed below. Where a later round corrected an earlier entry, the entry says so. Rounds continue until one finds nothing material.

## Rounds 1 and 2 (11 Dec 2026)

Round 1 reported no published verdict or number as wrong. It found two breaches of the repository's own rules and several gaps in the harness. Round 2 found seven statements that were wrong or not backed by their source and fourteen smaller ones. Each finding below names the fix. After the harness fixes, every matrix was run again: no verdict changed in any of the 4,820 cells that existed before, see "Effect on the results" at the end.

### Rules

- **R1-1.** A gate check held a list of words that do not belong in the text of this repository, so the list broke the rule that it checked. The check and its list were removed, also from the three commits that held them, and the scan now runs outside the repository in the release audit. The two gate 6 entries of 11 Dec 2026 in [verification-log.md](verification-log.md) still name that check and two commits that the rewrite replaced. Those commits are now 522b58e and 5b9a0c4, whose trees differ from the replaced ones only in `scripts/gate_checks.py`.
- **R1-2.** The equality mask in `corpus/tierA/a12_cmovznz_u64.c` repeated `FStar_UInt64_eq_mask` of the karamel library used by HACL\* line for line, with its names, while the comment called it this repository's own. The function now computes the mask in its own form, and the comment names the origin. The object code is the same in all 400 cells of the function.

### Harness

- **R1-3.** The Kyber files were compiled with `-w`, which also hid clang's report that GlobalISel fell back to SelectionDAG, so the check for such a fallback could not fail. The files are now compiled with the default warnings, the reports are read per function, and a cell is invalid only if the function under test fell back. `poly_frommsg` never does. Other functions of `poly.c`, `cbd.c` and `verify.c` do, in every `-fglobal-isel` cell, and `invntt` of `ntt.c` does in two cells (corrected in round 3). Self-test `globalisel_fallback_seen` and planted fault P19 show that the reader works. The earlier gate entries that report "GlobalISel fallbacks: 0" came from the check that could not fail.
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
- **R1-16.** RV32IMC cells had no instruction set check. The target feature check of R1-5 covers the compiler side, and D2 now also rejects atomic, floating point and Zicond instructions in RV32IMC code. Round 3 found that Capstone 5 does not decode Zicond at all, so that part of the check could not fire (R3-8).

### Statements

- **R2-1.** E9, the positive control for the flag variants, used the full S3 set with `-mllvm --x86-cmov-converter=false`, which the variants leave out on the microcontroller profiles. On x86-64 the other three flags alone leave the branch (now E12, 8 of 8 cells) and the cmov option alone removes it (now E13, 0 of 8). Round 3 found that E13 left out `-fno-vectorize` and redefined it (R3-2). The README now says that the S3 set works on x86-64 through that option, that S3 (Section IV-A) and S4 (Section 2) name the x86 cmov conversion as the cause, and that E9 is not a control for the variants here.
- **R2-2.** S3 evaluates its flags at O3 only (Section V, Table III), so E9's `-Os` cell had no source. It is now E11, without an expectation.
- **R2-3.** S4 Table 1 and Section 2 name no Clang version and no `-march`. E3, E6 and E7 assume Clang 18 from S4 Section 5.1. The README, the background notes and the list of open points now say so.
- **R2-4.** That seven of the eleven passes of S4 are new is S4's own marking in Table 4, while the S3 flag set already switches off the select-to-branch conversion of CodeGenPrepare. The descriptions of the passes are in S4 Section 7.2, not 7.1. Both are corrected.
- **R2-5.** The README did not say that both flag sets were designed for x86-64, that S4 recommends assembly or volatile for RISC-V, and that for its other platforms, among them 32-bit ARM, S4 reports that the extended set removes most remaining potential violations. It now says this and that the Cortex-M0+ result differs, as well as that the two flag variants give the same object code in 800 of 800 cells and the S3 variant differs from the plain form in 12.
- **R2-6.** "each pinned by SHA-256" overstated what was pinned. See R1-9.
- **R2-7.** "27 to 32 different secrets" counted runs, not distinct secrets. The README and the primer now say runs.
- **R2-8 and R2-10.** "LLVM expands a select into a branch" was too general and cited S4 Section 7.1. The primer now says that a select that survives to instruction selection becomes a branch on targets without conditional moves, with S4 Sections 7.2 and 8.2.
- **R2-9.** The primer cited S8 Table 3-1 for what IT does, which that table does not say, and the IT section of S9 had not been read. It has now been read, and the primer cites it.
- **R2-11.** By S7 Table 3.1 both Cortex-M0+ paths of the worked example take six cycles. The primer now says that the example shows a difference in control flow, not in time.
- **R2-12.** The primer now says that `ct_sel_and_or` mirrors BoringSSL's select without its value barrier.
- **R2-13.** "The detectors see control flow only" is not true of D3, which Memcheck lets see a secret used as an address (S11 section 4.5.1). None of the D3 reports here is of that kind. The README and the primer now say so. The number of reports given then was too low (R3-1).
- **R2-14.** See R1-14.
- **R2-15.** Quick start now says "every marked number".
- **R2-16.** "a default that a driver adds on its own cannot slip in" was not true. The README now lists what the check of the real invocation covers.
- **R2-17.** `make matrix` stopped after a time budget and did not explain where RQ1 writes. It now runs without a limit, and the README describes the RQ1 path. A fresh clone also failed on its first RQ1 run because `private/` did not exist, which is fixed.
- **R2-18.** The barrier is written as BoringSSL writes it, without `volatile`, while Mbed TLS and mlkem-native write `asm volatile`, and in `ct_add128` and `ct_ghash_halve` it sits on a carry and a bit, not on a mask. The README now says so. A check during the rounds rebuilt the 800 empty asm barrier cells with `__asm__ volatile`: the object code differs in 281 cells and the verdict in none. Round 3 made this check a variant of RQ3 (R3-14).
- **R2-19.** The comment of `config/expected_cases.json` gave 11 Dec 2026 for E9 and E10, which were committed on 10 Dec 2026 (ea2b219). It is corrected.
- **R2-20.** Corrections to the background notes: the venue status of S4, the levels of S2 Figure 3b, the section in which S2 uses "key-dependent", the libraries to which the flag counts of S4 apply, "names" instead of "targets", and open point 5, which E2 answers.
- **R2-21.** The README now says that S4 Table 1 counts plain `-O2` and `-O3` on x86-64 as affected and that its oracle is static, like D2.

### Found while fixing

- Two local functions of a linked cell could share a name (the machine outliner names its functions `OUTLINED_FUNCTION_0` in every object), and only one was kept, so a call to the other could not be resolved. A second local function of the same name now gets its address appended. This concerned one RQ1 cell.

### Effect on the results

All three matrices were run again with harness 0.2.0. In the 4,820 cells that existed before, no D1, D2 consistency, D3 or validity verdict changed. The object code changed in the clang 23.1.7 cells of the Cortex-M4 and the Cortex-M33, through `-mno-unaligned-access`. The number of runs grew for `ct_table_scan` and `ct_decompose_wrap`, so the largest number of runs per cell is now 54. D2's lists grew where an IT block ends in a conditional return and where a call or tail call was not counted before. RQ1 gained the 16 cells of E12 and E13.

## Round 3 (11 Dec 2026)

Round 3 reported no published verdict as wrong. It found one number that was too low, one cell set that changed two things at once, gaps in the checks of D2, D3 and the pins, and statements that were too general or not sourced.

### Results and harness

- **R3-1.** D3 kept at most ten reports per cell, and the README counted the kept ones: 136 reports in RQ1. Counted in full there are 176, none of them a secret used as an address. Each cell now stores the number of reports of each kind (`d3_report_counts`), and the README uses it.
- **R3-2.** E13, the cmov option of the S3 set without the other two flags, left out `-fno-vectorize` at `-O3`, so its cells changed two things against E12. E13 now keeps `-fno-vectorize` in every cell, like E12. The result is the same: 0 of 8 cells branch.
- **R3-3.** D3 did not use Memcheck's exit status, so a Memcheck error of another kind, such as an invalid read, could leave a cell clean. Such a cell is now invalid, and the exit status and the Valgrind version are stored with the cell. The description of D3 said that Memcheck reports a conditional move on the secret. It does not: Memcheck passes the undefined state on to the result. The new x86-64 control `ctl_cmov_select` must be clean in D1 and in D3 and records this limit.
- **R3-4.** No control had an IT block that writes the program counter under a condition on the secret. The control `ctl_it_return` on the Cortex-M4 and the Cortex-M33 returns early from an IT block when the secret bit is set. It must be flagged, and D2 must list the conditional return.
- **R3-5.** Two runs of a matrix were compared without the hashes of the linked objects and of the runtime, and without the harness version, so a cell run by an older harness could stay in a log. These fields are now compared, a cell logged by another harness version is run again, and the gates fail on one.
- **R3-6.** The fetch script checked the pins of the LLVM releases only. It now checks every pin, the system compiler and the tools included.

### D2

- **R3-7.** D2 lists IT blocks for the consistency check but does not count them as candidates. The README said "IT blocks on D2's list". It now says which instructions are candidates.
- **R3-8.** D2 did not check that it had decoded every code byte of a function. Capstone 5 does not decode the Zicond instructions, so a Zicond instruction would hide every instruction after it. D2 now compares the decoded bytes with the code bytes of the function, without its literal pools, and a cell with a byte it could not decode is invalid. Self-test `undecodable_code` and planted fault P21 show that the check works. Every cell of the three matrices is decoded in full.

### Pins and licences

- **R3-9.** The headers of each compiler and the Valgrind files that D3 uses were not pinned. Both are now pinned in `config/toolchains.json`, the headers with one hash over the files at the top level of the include directory. A first version also hashed the subdirectories and failed in CI, whose runner has other files there, which no cell includes.
- **R3-10.** The licences of the Python packages, of the LLVM tools and of Valgrind and its client request headers were not recorded, and codespell was pinned but not run. The licences are now in [sources.md](sources.md) and `config/toolchains.json`, and `make spell` runs codespell, also in CI.
- **R3-11.** `ct_minmax` followed the `minmax` function of the HAETAE reference code, which a reply in the S5 thread shows, too closely. It is written again in this repository's own form, with the same object code in all 80 cells. [sources.md](sources.md) now lists, for every corpus function, the code or paper it follows, the licence of that code and how close the function is.
- **R3-12.** The commits before the fix of R1-2 still hold the earlier form of `ct_cmovznz_u64`, and those before R3-11 the earlier form of `ct_minmax`. Before publication the history is rewritten so that no commit holds either, and the commit hashes named in this repository are mapped to the rewritten commits.

### Statements

- **R3-13.** The primer said that a `select` becomes a branch on targets without conditional moves, which is too general for this corpus: clang 15.0.6 and 17.0.6 build `ct_sel_and_or` without a branch on the Cortex-M0+ at every level. The primer now gives the RQ2 row of that function.
- **R3-14.** The primer counted the x86 cmov conversion among passes that act before instruction selection. It works on the conditional moves that instruction selection makes (S4 Figure 5). The `asm volatile` check of R2-18 was not part of the repository. It is now the RQ3 variant `asm_volatile_barrier`, with 800 more cells.
- **R3-15.** The README and the background notes did not say that S4 tested the S3 set and its own extension with BearSSL on six platforms (Section 7.3), and the background notes said that S4 does not cover microcontroller profiles, where S4 only names none. Both are corrected.
- **R3-16.** S1 tests each library at its latest release or stable version as of March 2023 (Section 4.2), not at "commits from March 2023". S2 checks variable-time instructions in Section 3.1, not in Sections 3 and 4. Both are corrected.
- **R3-17.** The primer described the D1 inputs as 24 random values. There are twelve random values, each followed by a copy with one bit flipped, and three runs with equal buffers for each pair of buffers that a function compares. The primer and the README now say so.
- **R3-18.** The README stated that every Cortex-M0+ cell that branches has IT-block instructions on the Cortex-M4 and the Cortex-M33, but `docs/results/rq2.md` did not show the count. It does now.
- **R3-19.** The comment of `ct_ghash_halve` named a CVE that no source of this repository gives, and BearSSL and RFC 7748 were missing from [sources.md](sources.md). The CVE is removed, and both sources are listed. The README said that the check of the real invocation covers the target CPU on every profile. RISC-V cells name no CPU, and the README now says what the check covers on each architecture.
- **R3-20.** Smaller corrections: the heading of `docs/results/rq1.md`, which now covers E11 to E13 as well, the command of claims row 34, the spelling "artefact", and the description of the assembly controls.

### Effect on the results

All three matrices were run again with harness 0.3.0. In every cell that existed before, the object code and the D1, D2 consistency, D3 and validity verdicts are unchanged. The eight cells of E13 were replaced by cells with `-fno-vectorize`, and RQ3 gained the 800 cells of the `asm volatile` barrier, whose verdicts are those of the empty asm barrier in all 800 cells.
