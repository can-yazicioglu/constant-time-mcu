# Background: what the four papers measured

This file summarises, in this repository's own words, what each paper did and found. Section numbers point into the versions listed in [sources.md](sources.md). Nothing here is copied from the papers. These notes were checked against the full texts in a second reading on 10 Dec 2026, which corrected four statements before the first commit. The review rounds of 11 to 14 Dec 2026 corrected more of them, see [review.md](review.md).

## S1. Breaking Bad (Schneider et al., ASIA CCS 2025)

**What was measured.** Whether compiled binaries of eight cryptographic libraries (HACL\*, Libsodium, Botan, BearSSL, BoringSSL, OpenSSL, WolfSSL, Mbed TLS, each at its latest release or stable version as of March 2023) contain secret-dependent control flow or memory accesses that the source does not contain (Sections 3 and 4.2).

**How.** A new emulation-based tool built on Qiling and Unicorn runs small programs that call the libraries' public APIs with different keys, with randomness fixed, and compares the traces, eight per experiment. Control-flow traces are compared up to the first difference and then realigned, so control-flow counts are a lower bound (Sections 4.1 and 4.2). Issues that come from the source are filtered with a hand-kept list of functions and files (Section 4.2).

**Scope.** Six architectures: x86-64, x86-i386, armv7, aarch64, RISC-V and MIPS-32. The appendix tables label the RISC-V target riscv64. GCC 5 to 13 and LLVM 5 to 18, with RISC-V only from version 10 of each. Levels -O0, -O1, -O2, -O3, -Ofast, -Os and -Oz (Section 4.2).

**Findings.** Secret-dependent control flow in 7.5% and secret-dependent memory access in 6.4% of the 5,716 binaries that compiled (Section 5.1). More affected binaries on MIPS, RISC-V and x86-i386 (Section 5.2). Named cases include HACL\* `cmovznz4` (branches on RISC-V and x86-i386 with LLVM 13 to 15 at every level except -O0, and on MIPS and armv7 with LLVM 14 and 15 at -Os and -Oz an address computed from the condition, so a secret-dependent memory access, Section 6.1), Botan's GHASH key schedule (LLVM 15, RISC-V, Section 6.2), BearSSL `check_scalar` (recent LLVM on RISC-V, Section 6.3) and the P-256 point addition of BoringSSL, `fiat_p256_point_add` (one condition split into two branches on armv7, MIPS and x86-i386, Section 6.4, named in Appendix A.3.3). The authors attribute the bitmask case to InstCombine forming a `select` that some backends lower to a branch (Section 7).

**Not covered.** Value barriers, volatile and inline assembly are not evaluated as protections. The paper names no Cortex-M (Thumb-only) profile, and its RISC-V tables name riscv64 only.

## S2. Do Compilers Break Constant-time Guarantees? (Gerlach et al., FC 2025)

**What was measured.** How compiler choice and options change data-obliviousness of building blocks, the NIST lightweight cryptography finalists and five libraries (OpenSSL 3.1.1, wolfSSL 5.6.3, Mbed TLS 3.4.1, BearSSL 0.6, libsodium 1.0.19) (Section 5).

**How.** DOCC, a pipeline of increasing cost: Dudect with performance counters, then DATA and Ctgrind, then Pitchfork symbolic execution, with optional binary rewriting for variable-time instructions, debranching, speculation emulation and coverage (Sections 3 and 4).

**Scope.** x86 only (Section 3). Compilers gcc, clang, icc or icx, aocc, tcc, CompCert and zig cc, versions not stated. Levels -O1, -O2, -O3, -Ofast and -Os, plus -Obranchless for CompCert (Section 4). Figure 3b also shows -O0.

**Findings.** 312 of 2,525 building-block test cases are not data-oblivious (Section 5.1). Building blocks change status in both directions after compilation (Section 5.1). OpenSSL AES built with `no-asm` has key-dependent memory accesses (Section 1). Section 5.2 calls this behaviour of `no-asm` non-data-oblivious.

**Not covered.** No architecture other than x86, no evaluation of value barriers.

## S3. Fun with flags (Geimer and Maurice, arXiv 2025)

**What was measured.** Which optimisation passes introduce constant-time violations, and whether disabling them with flags removes the violations (Sections III to V).

**How.** Microwalk on x86-64 binaries built with LLVM 12 and 18 and GCC 9 and 13 at -O3 and -Os, comparing vulnerable source lines across versions. Benchmarks from BearSSL, Mbed TLS and toy examples, among them Kyber's `poly_frommsg`. The toy examples are compiled with loop unrolling and vectorisation disabled (Section III-B).

**Findings.** LLVM 18 adds violations in BearSSL's RSA and ECDSA table accesses and in `poly_frommsg`, which LLVM 12 does not (Section III-C). For LLVM the responsible passes are loop unswitching, loop vectorisation and the x86 cmov conversion, after InstCombine has formed a `select` (Section IV-A). The cmov conversion causes the `poly_frommsg` violation (Section IV-A). For GCC: jump threading, path splitting and loop unswitching around the ternary operator (Section IV-B). Disabling them with `-mllvm --x86-cmov-converter=false -mllvm --disable-cgp-select2branch=true -mllvm --unswitch-threshold=1 -fno-vectorize` for LLVM, and `-fno-unswitch-loops -fno-thread-jumps -fno-split-paths` for GCC, removes all violations that the compilers added to the constant-time code of their benchmark and, for LLVM, tends to reduce their number in the code that is not constant-time (Section V-A), at a small cost (Section V-B). The first two LLVM options switch off the cmov conversion in the x86 back end and in CodeGenPrepare. The flags are evaluated with LLVM 18 and GCC 13 at -O3 (Table III).

**Not covered.** Only x86-64 (Microwalk handles 64-bit binaries only, Section III-C).

## S4. CTGREP (Liu et al., IEEE S&P 2027, minor revision)

**What was measured.** Where, how and under which configurations LLVM introduces potential constant-time violations in seven whole libraries (Sections 4 to 8).

**How.** An instrumented LLVM records branches and conditionally computed addresses before and after every pass. A branch present in the final Machine IR but not in the unoptimised IR is a potential control-flow violation. Secret dependence is confirmed afterwards (Section 4).

**Scope.** Clang 14, 18 and 20, with the qualitative evaluation on Clang 18 (Section 5.1). Platforms AArch64, 64-bit RISC-V, x86-64, 32-bit ARM, MIPS32EL and MIPS64 (Section 5.1). 4,318 concrete flags, each tested with each of -O0 to -Oz on the three libraries of the first phase (Sections 5.1 and 5.2.1). The other four libraries were tested with about 150 flags per compiler version, those that the first phase found problematic (Section 5.2.2).

**Findings.** With Clang 18, 311 potential violations, 225 confirmed to process secrets, 48 cases addressed with developers, two CVEs (Section 6). Eleven problematic passes (Section 7.1, Table 4). Table 4 marks seven of them as not discussed by S3, although the S3 flag set already switches off the select-to-branch conversion of CodeGenPrepare (S3 Section V). Section 7.2 describes these passes: SelectOptimize, which runs by default only on AArch64, CodeGenPrepare, the Finalize ISel pass, which turns pseudo conditional moves into branches on targets without conditional moves such as RISC-V, and the instruction selection of several targets. For Clangover its Table 1 lists x86-64 at every level except -O0, RISC-V with `-fglobal-isel` at every level except -O0, and AArch64 at -O3 with two `select` tuning flags (Section 2). Table 1 and Section 2 name no Clang version and no `-march`. S4 tests the flag set of S3 with Clang 18 and BearSSL on its six platforms. On x86-64 the set is effective for nearly all configurations, with two flags that bypass it, and S4 extends it there with `-mllvm --disable-select-optimize=true -mllvm --fast-isel=false`. On the other platforms the S3 set is less effective. RISC-V stays more prone to violations, and the authors recommend assembly or volatile there. For the remaining platforms the extended set removes most of the remaining potential violations (Section 7.3).

**Not covered.** S4 names no microcontroller profile, and its 32-bit ARM platform is not described further. Only LLVM.

## What this repository replicates and what it extends

- **Replication (RQ1).** The Clangover configurations of S5, S3 and S4 Table 1 on x86-64, and the S4 Table 1 configuration on 64-bit RISC-V, with the pre-fix and post-fix Kyber reference code.
- **Extension (RQ2, RQ3).** None of the four papers names the Thumb-only M-profile architectures (ARMv6-M, ARMv7E-M, ARMv8-M Mainline) or RV32 among its targets. None measures how the deployed value barriers (empty inline assembly, volatile global) hold on those profiles. S3 evaluates its flag set on x86-64 only, and S4 tests the S3 set with BearSSL on its six platforms and reports its extension for x86-64 and for its platforms other than RISC-V, without naming the profile of its 32-bit ARM platform (Sections 5.1 and 7.3). This repository measures these on a small fixed corpus with four clang versions.

## Points this repository is unsure about

1. S1 Table 3 (HACL\* `cmovznz4`) does not fully match the text of Section 6.1 for LLVM 15 on riscv64. The text says all levels except -O0, the table marks fewer levels. The symbol legend of the appendix tables is not stated in the text.
2. S1 gives 14 LLVM versions in Section 4.2 and 13 in the contributions list. The text says RISC-V is supported in 8 of 17 compiler versions.
3. S2 lists seven compilers in Section 4 and six in the abstract and Figure 3b, and gives different headline totals in different sections.
4. S4 does not give the exact `-march` or ABI for its 64-bit RISC-V platform, nor which profile its 32-bit ARM platform is, nor the Clang version of its Table 1. E3, E6 and E7 assume Clang 18 (S4 Section 5.1).
5. S5 says plain -O2 and -O3 contain the branch next to vectorised code and that the vectorised path appears to run. Answered by E2 for the builds here: the scalar path runs only when the two buffers overlap, which the function tests on the pointers.
