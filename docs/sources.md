# Sources

Every source this repository relies on. Each entry gives the full citation, where it was read, the date it was opened, what this repository takes from it and how much of it was read. A source that could not be opened carries no claim.

Marks: **read in full**, **read in part**, **not read**.

## Papers

### S1. Schneider, Lain, Puddu, Dutly and Čapkun (ASIA CCS 2025)

M. Schneider, D. Lain, I. Puddu, N. Dutly and S. Čapkun. "Breaking Bad: How Compilers Break Constant-Time Implementations". Proceedings of the 20th ACM Asia Conference on Computer and Communications Security (ASIA CCS '25), pages 1690 to 1706, published 24 August 2025. DOI [10.1145/3708821.3733909](https://doi.org/10.1145/3708821.3733909). Preprint arXiv [2410.13489](https://arxiv.org/abs/2410.13489).

- Opened: 10 Dec 2026. Read the HTML of arXiv version 2 (2 Sep 2025), which carries the ASIA CCS DOI and a CC BY licence. Page range and publication date checked on the ACM Digital Library page on the same day.
- Taken: the architectures, compiler versions and optimisation levels the study covers, the trace-based detection method, the named library cases with their configurations, the compiler mechanisms the authors describe (Sections 4 to 7 and Appendix A).
- Mark: **read in full**.

### S2. Gerlach, Pietsch and Schwarz (FC 2025)

L. Gerlach, R. Pietsch and M. Schwarz. "Do Compilers Break Constant-time Guarantees?". Financial Cryptography and Data Security (FC 2025). Venue as listed on the [CISPA publication page](https://cispa.de/en/research/publications/84593-do-compilers-break-constant-time-guarantees-) (checked 10 Dec 2026). Author PDF: [misc0110.net](https://misc0110.net/web/files/docc_fc25.pdf). Artifact: [cispa/constant-time-compilers](https://github.com/cispa/constant-time-compilers).

- Opened: 10 Dec 2026. Read the full text of the author PDF.
- Taken: the DOCC pipeline and its checkers, the x86 scope, the compilers and optimisation levels, the libraries and versions, the building-block results (Sections 3 to 6 and Appendices A and B).
- Not verified: proceedings volume, page numbers and DOI. The PDF does not print them.
- Mark: **read in full**.

### S3. Geimer and Maurice (arXiv 2025)

A. Geimer and C. Maurice. "Fun with flags: How Compilers Break and Fix Constant-Time Code". arXiv [2507.06112](https://arxiv.org/abs/2507.06112), version 1, 8 Jul 2025. Artifact: Zenodo record 15207769 (not opened, zenodo.org is not reachable from the build machine).

- Opened: 10 Dec 2026. Read the HTML of version 1, the only version on that date.
- Taken: the Microwalk-based comparison of LLVM 12 and 18 and GCC 9 and 13 at O3 and Os on x86-64, the pass analysis (InstCombine, loop unswitching, loop vectorisation, x86 cmov conversion), the flag-based mitigation and its exact spellings, the observation about poly_frommsg under LLVM 18 (Sections III to V and the appendix).
- Mark: **read in full**.

### S4. Liu, Martínez Gavier, Zhang, Böhme and Barthe (S&P 2027)

J. Liu, L. Martínez Gavier, Z. Zhang, M. Böhme and G. Barthe. "Analyzing Compiler-induced Constant-time Violations with Compiler at Scale". IACR Cryptology ePrint Archive, Paper [2026/2653](https://eprint.iacr.org/2026/2653), received 26 Oct 2026, revised 29 Oct 2026, CC BY. Listed there as IEEE Symposium on Security and Privacy 2027 (minor revision). Artifact: [doi.org/10.5281/zenodo.22837955](https://doi.org/10.5281/zenodo.22837955) (not opened).

- Opened: 10 Dec 2026. Read the ePrint page and the full text of the PDF.
- Taken: the CTGREP method (differential analysis of LLVM IR and Machine IR), the clang versions (14, 18, 20), the six platforms, the eleven passes of its Table 4, the extended flag mitigation, the Clangover configurations of its Table 1 (Sections 2 to 9 and Appendices).
- Mark: **read in full**.

## Reports and code history

### S5. Clangover report

A. Purnal. "Compiler-introduced timing leak in Kyber reference implementation". NIST pqc-forum, 3 June 2024, with the replies up to 16 July 2024. [Thread](https://groups.google.com/a/list.nist.gov/g/pqc-forum/c/hqbtIGFKIpU). Listed as CVE-2024-37880 in S4.

- Opened: 10 Dec 2026, live page read in the browser.
- Taken: function (poly_frommsg), compiler versions (Clang 15 to 18, x86), the flag sets that give a branch (`-Os`, `-O1`, `-O2 -fno-vectorize`, `-O3 -fno-vectorize`) and the remark on plain `-O2` and `-O3`. From the replies: the concern about link-time optimisation and the volatile global value barrier. No attack code was opened or used.
- Mark: **read in full**.

### S6. Kyber reference fix

pq-crystals/kyber, commit [9b8d306](https://github.com/pq-crystals/kyber/commit/9b8d30698a3e7449aeb34e62339d4176f11e3c6c) (3 June 2024), parent b628ba7.

- Opened: 10 Dec 2026.
- Taken: the fix moves the masking into a new function cmov_int16 in verify.c, a separate translation unit. The code at b628ba7 is the pre-fix state.
- Mark: **read in full** (the diff).

## Library sources read for the protections (fetched by `scripts/fetch_sources.py`, never committed)

| Library | Tag | File | What it shows |
|---|---|---|---|
| OpenSSL | openssl-4.1.1 | include/internal/constant_time.h | value_barrier with an empty asm statement, volatile local copy as fallback |
| BoringSSL | 0.20261208.0 | crypto/internal.h | value_barrier_w with an empty asm statement, applied to the mask in constant_time_select_w |
| Mbed TLS | v3.6.8 | library/constant_time_impl.h | mbedtls_ct_compiler_opaque with an empty asm statement, XOR with a volatile global zero as fallback, Arm assembly for some primitives |
| mlkem-native | v2.1.0 | mlkem/src/verify.h | mlk_value_barrier with an empty asm statement, XOR with a volatile global zero as fallback |

- Opened: 10 Dec 2026. Mark: **read in part** (the barrier sections only).

## Compiler facts

- `__builtin_ct_select`: proposed for Clang in llvm-project pull request 166703 and described by Trail of Bits on 2 Dec 2025. Checked on 10 Dec 2026 with `__has_builtin` in all four tested compilers: not available. **read in part**.
- Clang 23.1.0 release notes: no constant-time builtin mentioned. **read in part**.
