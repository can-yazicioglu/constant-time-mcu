# Sources

Every source this repository relies on. Each entry gives the full citation, where it was read, the date it was opened, what this repository takes from it and how much of it was read. A source that could not be opened carries no claim.

Marks: **read in full**, **read in part**, **not read**.

## Papers

### S1. Schneider, Lain, Puddu, Dutly and Čapkun (ASIA CCS 2025)

M. Schneider, D. Lain, I. Puddu, N. Dutly and S. Čapkun. "Breaking Bad: How Compilers Break Constant-Time Implementations". Proceedings of the 20th ACM Asia Conference on Computer and Communications Security (ASIA CCS '25), pages 1690 to 1706, published 24 August 2025. DOI [10.1145/3708821.3733909](https://doi.org/10.1145/3708821.3733909). Preprint arXiv [2410.13489](https://arxiv.org/abs/2410.13489).

- Opened: 10 Dec 2026. Read the HTML of arXiv version 2 (2 Sep 2025), which carries the ASIA CCS DOI and a CC BY 4.0 licence. Page range and publication date checked on the ACM Digital Library page on the same day.
- Taken: the scope of the study (Section 3), the architectures, compiler versions and optimisation levels it covers, the trace-based detection method, the named library cases with their configurations, the compiler mechanisms the authors describe (Sections 4 to 7 and Appendix A), and the code that Figures 1(b), 5(a), 6(a) and 7 print.
- Mark: **read in full**.

### S2. Gerlach, Pietsch and Schwarz (FC 2025)

L. Gerlach, R. Pietsch and M. Schwarz. "Do Compilers Break Constant-time Guarantees?". Financial Cryptography and Data Security (FC 2025). Venue as listed on the [CISPA publication page](https://cispa.de/en/research/publications/84593-do-compilers-break-constant-time-guarantees-) (checked 10 Dec 2026). Author PDF: [misc0110.net](https://misc0110.net/web/files/docc_fc25.pdf). Artefact: [cispa/constant-time-compilers](https://github.com/cispa/constant-time-compilers) (not opened).

- Opened: 10 Dec 2026. Read the full text of the author PDF. The passages that [background.md](background.md) relies on checked again on 11 Dec 2026.
- Taken: the DOCC pipeline and its checkers, the x86 scope, the compilers and optimisation levels, the libraries and versions, the building-block results, the OpenSSL `no-asm` finding (Sections 1, 3 to 6 and Appendices A and B, Figure 3).
- Not verified: proceedings volume, page numbers and DOI. The PDF does not print them.
- Mark: **read in full**.

### S3. Geimer and Maurice (arXiv 2025)

A. Geimer and C. Maurice. "Fun with flags: How Compilers Break and Fix Constant-Time Code". arXiv [2507.06112](https://arxiv.org/abs/2507.06112), version 1, 8 Jul 2025, licence CC BY-NC-SA 4.0 (arXiv page). Artefact: Zenodo record 15207769 (not opened, zenodo.org is not reachable from the build machine).

- Opened: 10 Dec 2026. Read the HTML of version 1, the only version on that date. Read again on the live page on 11 Dec 2026, when version 1 was still the only version: Sections III-B, III-C, IV-A and V with Tables I and III.
- Taken: the definition of the x86 cmov conversion (Section II-C), the Microwalk-based comparison of LLVM 12 and 18 and GCC 9 and 13 at O3 and Os on x86-64, the toy examples built with unrolling and vectorisation disabled, the pass analysis (InstCombine, loop unswitching, loop vectorisation, x86 cmov conversion, which causes the poly_frommsg violation), the flag-based mitigation, its exact spellings and its evaluation with LLVM 18 and GCC 13 at O3 (Sections III to V and the appendix).
- Mark: **read in full**.

### S4. Liu, Martínez Gavier, Zhang, Böhme and Barthe (S&P 2027)

J. Liu, L. Martínez Gavier, Z. Zhang, M. Böhme and G. Barthe. "Analyzing Compiler-induced Constant-time Violations with Compiler at Scale". IACR Cryptology ePrint Archive, Paper [2026/2653](https://eprint.iacr.org/2026/2653), received 26 Oct 2026, metadata updated 29 Oct 2026, CC BY. Listed there as IEEE Symposium on Security and Privacy 2027 (minor revision). Artefact: [doi.org/10.5281/zenodo.22837955](https://doi.org/10.5281/zenodo.22837955) (not opened).

- Opened: 10 Dec 2026. Read the ePrint page and the full text of the PDF. On 11 Dec 2026 the live version list showed one PDF, of 26 Oct 2026, and a metadata update on 29 Oct 2026, so the PDF read is the current one. Passages used here checked again on that day.
- Taken: the CTGREP method (differential analysis of LLVM IR and Machine IR), the clang versions (14, 18, 20) and the focus on Clang 18 (Section 5.1), the six platforms, the two phases of flag testing (Section 5.2), the eleven passes of its Table 4 and their descriptions (Sections 7.1 and 7.2), the extended flag mitigation and its evaluation per platform (Section 7.3), the effect of missing conditional moves on RISC-V (Section 8.2), the Clangover configurations of its Table 1 (Section 2) (Sections 2 to 9 and Appendices).
- Mark: **read in full**.

## Reports and code history

### S5. Clangover report

A. Purnal. "Compiler-introduced timing leak in Kyber reference implementation". NIST pqc-forum, 3 June 2024, with the replies up to 16 July 2024. [Thread](https://groups.google.com/a/list.nist.gov/g/pqc-forum/c/hqbtIGFKIpU). S4 names the case CVE-2024-37880 (Section 2).

- Opened: 10 Dec 2026, live page read in the browser.
- Taken: function (poly_frommsg), compiler versions (Clang 15 to 18, x86), the flag sets that give a branch (`-Os`, `-O1`, `-O2 -fno-vectorize`, `-O3 -fno-vectorize`) and the remark on plain `-O2` and `-O3`. From the replies: the concern about link-time optimisation and the volatile global value barrier, and the `minmax` function of the HAETAE reference code (reply of 15 July 2024), whose arithmetic `ct_minmax` follows in its own form. No attack code was opened or used.
- Mark: **read in full**.

### S6. Kyber reference fix

pq-crystals/kyber, commit [9b8d306](https://github.com/pq-crystals/kyber/commit/9b8d30698a3e7449aeb34e62339d4176f11e3c6c) (3 June 2024), parent b628ba7.

- Opened: 10 Dec 2026.
- Taken: the fix moves the masking into a new function cmov_int16 in verify.c, a separate translation unit. The code at b628ba7 is the pre-fix state. At both commits, cmov in verify.c applies an empty asm statement to its condition byte before the negation (read in the fetched sources on 11 Dec 2026).
- Mark: **read in full** (the diff).

## Library sources read for the protections (fetched by `scripts/fetch_sources.py`, never committed)

| Library | Tag | File | What it shows |
|---|---|---|---|
| OpenSSL | openssl-4.1.1 | include/internal/constant_time.h | value_barrier with an empty `__asm__` statement, volatile local copy as fallback |
| BoringSSL | 0.20261208.0 | crypto/internal.h | value_barrier_w with an empty `__asm__` statement without volatile, applied to the mask in constant_time_select_w |
| Mbed TLS | v3.6.8 | library/constant_time_impl.h | mbedtls_ct_compiler_opaque with an empty `asm volatile` statement, XOR with a volatile global zero as fallback, Arm assembly for some primitives |
| mlkem-native | v2.1.0 | mlkem/src/verify.h | mlk_value_barrier with an empty `__asm__ volatile` statement, XOR with a volatile global zero as fallback |

- Opened: 10 Dec 2026, the forms of the asm statements checked again on 11 Dec 2026. Mark: **read in part** (the barrier sections, and in BoringSSL also `constant_time_select_w`, `constant_time_lt_w` and `constant_time_is_zero_w`, which the corpus follows).

## Code that the corpus mirrors

Every Tier A function was written for this repository. Several of them are one-line idioms that follow a library expression closely, and the table names that code and its licence. Where a function follows code that a paper or a report prints, the table names the S number and the figure or table, and no code beyond those lines and the code that the row names was taken.

| Function | Follows | Licence of that code | How close |
|---|---|---|---|
| `ct_sel_and_or` | BoringSSL `constant_time_select_w` (tag above), S1 Figure 1(b), which S1 takes from Aumasson's Cryptocoding (below) | printed in S1 (CC BY 4.0), BoringSSL code Apache-2.0, Cryptocoding licence not found | same expression, without the value barrier |
| `ct_sel_xor` | BearSSL `MUX` (below) | MIT | same expression |
| `ct_cswap` | RFC 7748 Section 5, `cswap` (below) | not applicable, pseudocode | written from the pseudocode |
| `ct_cmov_buf` | Kyber reference `cmov` in verify.c (S6 commits) | CC0-1.0 OR Apache-2.0 | same loop, without the empty asm statement |
| `ct_eq` | BearSSL `EQ` (below) | MIT | same expression |
| `ct_lt_mask` | BoringSSL `constant_time_lt_w` | Apache-2.0 | same expression |
| `ct_is_zero_mask` | BoringSSL `constant_time_is_zero_w` | Apache-2.0 | same expression |
| `ct_verify` | Kyber reference `verify` in verify.c | CC0-1.0 OR Apache-2.0 | same loop |
| `ct_table_scan` | the BearSSL table access as S3 Figure 3(a) prints it | printed in S3 (CC BY-NC-SA 4.0), BearSSL code MIT | the same masked OR of every entry, one word per entry, own form |
| `ct_csubq` | the Libgcrypt Kyber line that S4 Table 10 prints, which with the subtraction before it is `csubq` of the earlier Kyber reference code (below) | printed in S4 (CC BY), Libgcrypt code LGPL-2.1-or-later and also CC0 OR Apache-2.0, licence of the earlier `csubq` not checked | same two lines as `csubq`, in 32 bits |
| `ct_frommsg_bits` | Kyber reference `poly_frommsg` at b628ba7 | CC0-1.0 OR Apache-2.0 | same loop body, on 4 bytes instead of 32 |
| `ct_cmovznz_u64` | HACL\* `cmovznz4` as S1 Figure 5(a) prints it, and karamel `FStar_UInt64_eq_mask` (both below) | printed in S1 (CC BY 4.0), HACL\* code Apache 2.0 and its generated C code also MIT, karamel Apache 2.0 and MIT | same select expression, the equality mask in its own form |
| `ct_add128` | the Botan 128-bit helper type as S1 Figure 7 prints it | printed in S1 (CC BY 4.0), Botan code under BSD-2-Clause | same expressions |
| `ct_ghash_halve` | the Botan GHASH step as S1 Figure 6(a) prints it | printed in S1 (CC BY 4.0), Botan code under BSD-2-Clause | same expressions |
| `ct_minmax` | HAETAE `minmax` as the S5 reply of 15 July 2024 shows it, the same arithmetic as the `int32` minmax of djbsort | djbsort public domain (below), HAETAE licence not found | same arithmetic, own names |
| `ct_decompose_wrap` | the ML-DSA line of `decompose` that S4 Table 7 prints | printed in S4 (CC BY), PQClean ML-DSA code public domain (CC0) | same expression |
| `ct_xts_double` | the Libgcrypt XTS carry line that S4 Table 10 prints | printed in S4 (CC BY), Libgcrypt code LGPL-2.1-or-later | same expression for the carry |

### BearSSL

T. Pornin, BearSSL, file src/inner.h, branch master, MIT licence (header of the file). https://bearssl.org/gitweb/?p=BearSSL;a=blob_plain;f=src/inner.h;hb=HEAD

- Opened: 11 Dec 2026, read with the web tools, not fetched into the build.
- Taken: the definitions of MUX, EQ and NOT.
- Mark: **read in part** (those functions and the licence header).

### Cryptocoding

J.-P. Aumasson, Cryptocoding, 2019, https://github.com/veorq/cryptocoding, which S1 names as reference 5, the source of the select of its Figure 1. The repository page states no licence: its file list shows only the README, which has no licence section, and the page shows no licence (read with the web tools on 12 Dec 2026).

- Opened: 12 Dec 2026, read with the web tools, not fetched into the build.
- Taken: nothing beyond the select that S1 Figure 1(b) prints.
- Mark: **read in part** (the repository page, for its licence).

### Botan and djbsort

Botan is released under the Simplified BSD licence, BSD-2-Clause, as the Botan README states (https://github.com/randombit/botan) and the Debian copyright file of the botan package records (https://tracker.debian.org/media/packages/b/botan/copyright-2.17.3dfsg-2), both read through web search on 11 Dec 2026. No Botan code was read beyond the lines that S1 prints in Figures 6(a) and 7. Mark: **read in part** (the licence statements).

djbsort, file int32/portable4/sort.c of release 20180710, https://sorting.cr.yp.to/djbsort-20180710/int32/portable4/sort.c.html

- Opened: 11 Dec 2026, read with the web tools.
- Taken: nothing. Its `minmax` has the arithmetic of the HAETAE code in the S5 reply, which `ct_minmax` follows. djbsort is placed in the public domain, with the SPDX identifiers LicenseRef-PD-hp OR CC0-1.0 OR 0BSD OR MIT-0 OR MIT (https://sorting.cr.yp.to/license.html, read on 11 Dec 2026).
- Mark: **read in part** (that function).

### Libgcrypt, PQClean and the earlier Kyber reference code

- Libgcrypt cipher/cipher-xts.c holds `u64 carry = -(hi >> 63) & 0x87;` under LGPL-2.1-or-later (https://searchfox.org/comm-central/source/third_party/libgcrypt/cipher/cipher-xts.c). The Kyber files of Libgcrypt are under LGPL-2.1-or-later and may also be used under CC0 OR Apache-2.0, the licence of the original code (https://dev.gnupg.org/rCeec1a576dbd080eb54ad7c6027271fe3f71c8847?diff=1, the view that shows the changed file headers).
- PQClean ML-DSA-44 is in the public domain, CC0 (https://raw.githubusercontent.com/PQClean/PQClean/master/crypto_sign/ml-dsa-44/clean/LICENSE).
- The earlier Kyber reference code has `csubq`: `a -= KYBER_Q` and then `a += (a >> 15) & KYBER_Q`, read in PQClean kyber512 as s2n-tls carries it (https://opensource.netapp.com/Active_Data_Connector/1.6/source/aws-sdk-cpp/s2n-tls/pq-crypto/kyber_r2/reduce.c). That page shows no licence, and the licence of this earlier copy was not checked. The Kyber reference code at the pinned commits is under CC0-1.0 OR Apache-2.0 (`config/sources.json`). Its LICENSE adds that its Keccak code comes from public domain code, and the top of `fips202.c`, which every RQ1 cell compiles, names that code: the implementation in SUPERCOP crypto_hash/keccakc512/simple by Ronny Van Keer and TweetFips202 by Gilles Van Assche, Daniel J. Bernstein and Peter Schwabe.
- Opened: 11 Dec 2026, read with the web tools, not fetched into the build. Mark: **read in part** (those lines, and the licence headers where the pages show them).

### RFC 7748

A. Langley, M. Hamburg and S. Turner. "Elliptic Curves for Security". RFC 7748, January 2016. https://www.rfc-editor.org/rfc/rfc7748

- Opened: 11 Dec 2026.
- Taken: the `cswap` step of the Montgomery ladder, a mask from the swap bit applied to the XOR of the two values (Section 5).
- Mark: **read in part** (Section 5).

### HACL\*

HACL\* repository, https://github.com/hacl-star/hacl-star, README, section on the licence: all its code under Apache 2.0, and the generated C code also under MIT.

- Opened: 11 Dec 2026, read with the web tools.
- Taken: nothing beyond the lines of `cmovznz4` that S1 prints in Figure 5(a).
- Mark: **read in part** (the licence statement).

### karamel support library of HACL\*

FStarLang/karamel, file krmllib/dist/minimal/FStar_UInt_8_16_32_64.h, branch master, licensed Apache 2.0 and MIT. https://github.com/FStarLang/karamel

- Opened: 11 Dec 2026, read with the web tools, not fetched into the build.
- Taken: the arithmetic of FStar_UInt64_eq_mask, which the equality mask of `ct_cmovznz_u64` follows in its own form.
- Mark: **read in part** (that function).

## Tools and Python packages

The compilers, the linker, the disassembler and the files of Valgrind that D3 runs (the Debian wrapper `/usr/bin/valgrind`, which D3 starts, the launcher, the Memcheck tool, its preload objects, its default suppressions and the two client request headers) are pinned in [config/toolchains.json](../config/toolchains.json), each with its licence: the LLVM tools under Apache-2.0 WITH LLVM-exception, Valgrind under GPL-2.0-or-later, and its client request headers memcheck.h and valgrind.h under a BSD-style licence that the headers state. The licence files of LLVM (`llvm/LICENSE.TXT` at the tags llvmorg-15.0.6, llvmorg-17.0.6, llvmorg-18.1.3 and llvmorg-23.1.7, and `clang/LICENSE.TXT` at llvmorg-15.0.6, read with the web tools on 12 Dec 2026) also give the legacy University of Illinois/NCSA licence, and say that third-party code in the project is under other terms, which a licence file in its own folder or the top of each of its files states, such as the Unicode, Inc. terms of `llvm/lib/Support/ConvertUTF.cpp` and the BSD-2-Clause licence of `llvm/lib/Support/xxhash.cpp` (read at llvmorg-15.0.6). For the Ubuntu packages of LLVM 18, the Debian copyright files (`/usr/share/doc/clang-18/copyright`, and the same file of libclang-cpp18, libllvm18, lld-18 and llvm-18) list such parts under MIT, BSD-3-Clause, the Python licence and a public domain dedication. Six of the top-level headers of each of the four compilers (`arm_fp16.h`, `arm_neon.h`, `avx512vlvp2intersectintrin.h`, `avx512vp2intersectintrin.h`, `avxvnniintrin.h` and `keylockerintrin.h`) state the MIT licence. Some carry no licence line: `hexagon_types.h` of clang 15.0.6, 17.0.6 and 18.1.3, which carries only a copyright notice of "Qualcomm Innovation Center, Inc." (that of clang 23.1.7 states Apache-2.0 WITH LLVM-exception), `velintrin_gen.h` of all four, and `hlsl_alias_intrinsics_gen.inc` and `hlsl_inline_intrinsics_gen.inc` of clang 23.1.7, which say that clang-tblgen generated them. The compilers, the linker and the disassembler also load shared libraries of the system, which are not pinned and which `ldd` lists for each of them: the C library (glibc, below) and the C++ and GCC runtime libraries of GCC 14, libstdc++ and libgcc_s, under GPL-3.0-or-later with the GCC Runtime Library Exception 3.1 (`/usr/share/doc/gcc-14-base/copyright`), for all of them, zlib for all of them but clang 15.0.6, which `ldd` finds as the zlib-ng build `/usr/local/lib/libz.so.1` (a link to `libz.so.1.3.1.zlib-ng`, under the zlib licence that `/usr/local/share/doc/zlib-ng/LICENSE.md` gives), zstd (BSD-3-Clause or GPL-2.0) and the terminfo library of ncurses (MIT/X11) for clang 17.0.6 and the Ubuntu LLVM 18 tools, and for these tools also libffi, libedit, libxml2, ICU, liblzma, libbsd and libmd, with libcurl and the libraries that it loads for llvm-objdump. The Debian copyright file of each of these packages states its licence and lists its files under other terms, such as `lib/dictBuilder/divsufsort.*` of zstd under Expat and `ncurses/tinfo/read_termcap.c` of the terminfo library under BSD-3-Clause (`/usr/share/doc/PACKAGE/copyright`, read on 12 Dec 2026). The launcher of Valgrind loads only the C library, and its Memcheck tool loads no shared library. The Python packages are pinned in [requirements.lock](../requirements.lock). The table gives for each package the licence that its metadata and its licence files give, the files that state the licence of another party, and the code that comments in its files say is copied, adapted, borrowed, imported, lifted, ported, stolen, taken or vendored from, originally from or based on code of another project or of the Python standard library, with the licence of that code where it was read. It leaves out lists of names or values, such as the keywords and built-in names of languages, colour schemes, what comments say comes from a specification or from the same package, and comments that credit a person or say only that something is inspired by, modelled on or mimics another work (all checked on 11 and 12 Dec 2026):

| Package | Version | Licence |
|---|---|---|
| capstone | 5.0.9 | BSD-3-Clause (LICENSE.TXT in the wheel). The Capstone repository also gives the LLVM release licence (University of Illinois/NCSA) for the code it derives from LLVM (LICENSE_LLVM.TXT at the 5.0.9 tag, read with the web tools on 12 Dec 2026), which the wheel does not carry |
| codespell | 2.4.3 | GPL-2.0-only, with its dictionary files (`codespell_lib/data/dictionary*.txt`), which are derived from English Wikipedia, under CC BY-SA 3.0, as the licence section of its metadata states |
| iniconfig | 2.3.1 | MIT |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause, with `packaging/licenses/__init__.py`, which is adapted from hatch and carries the MIT licence of hatch (Ofek Lev), as the file states |
| pluggy | 1.7.0 | MIT |
| pyelftools | 0.33 | public domain, with the construct library that it bundles under MIT (`elftools/construct/LICENSE` of the pyelftools repository at v0.33, read with the web tools on 12 Dec 2026) |
| Pygments | 2.21.0 | BSD-2-Clause. The Robot Framework lexer (`pygments/lexers/robotframework.py`) is under Apache-2.0 (Nokia Siemens Networks), as the file states, and says that code in it is copied from Robot Framework 2.7.5, and the file of the Solarized style (`pygments/styles/solarized.py`) says that the Solarized themes are under MIT. Comments in six other files say that code in them is adapted or borrowed from, or based on, code of other projects: `pygments/lexers/configs.py` (the tomllib module of CPython, PSF-2.0), `pygments/formatters/terminal256.py` (the xterm256-conv tool of Wolfgang Frisch), `pygments/modeline.py` (pymodeline), `pygments/lexers/mips.py` (the Emacs MIPS mode of hlissner, MIT), `pygments/lexers/minecraft.py` (a pattern borrowed from "Github's mcfunction") and `pygments/lexers/stata.py` (`synlightlist.ado`, the `stata.js` of highlight.js and the `stata.vim` of vim-stata, which its README puts under the terms of Vim). The files give no licence for these sources. The licences of emacs-mips-mode and vim-stata were read on their pages with the web tools on 12 Dec 2026, that of CPython is the licence of Python below, and no licence was read for the other sources |
| pytest | 9.2.0 | MIT, with code that comments in its files say is copied, adapted, ported or taken from elsewhere: from the CPython standard library, which is under PSF-2.0 (in `_pytest/_io/pprint.py`, `_pytest/pathlib.py`, `_pytest/compat.py`, `_pytest/config/__init__.py`, `_pytest/recwarn.py` and `_pytest/terminal.py`), from the py library, which is under MIT (in `_pytest/_io/terminalwriter.py`, copied from py 1.8.1, and in `_pytest/pathlib.py`), from pytest-xdist, which is under MIT (in `_pytest/reports.py`), and in `_pytest/doctest.py` from a plugin of the nltk project, which is under Apache-2.0, and from the numtest extension, whose repository states no licence (nltk, numtest, py and pytest-xdist read with the web tools on 12 Dec 2026). Besides these, `py.py` installs `_pytest/_py/error.py` and `_pytest/_py/path.py` as the modules py.error and py.path when the py library is not installed, and these two files state no licence of their own |
| ruff | 0.17.7 | MIT, with the code from other projects that its licence file lists with their licences (among them Flake8, isort, pycodestyle, Pyflakes, Pyright and RustPython), and the Rust crates of its binary under the licence expressions that the CycloneDX SBOM in its dist-info (`sboms/ruff.cyclonedx.json`) gives for each of the 301 crates that it marks as required (it marks 16 more as excluded). Most of them can be used under MIT or Apache-2.0. Others are under Unicode-3.0, MPL-2.0, Zlib, BSD-3-Clause, ISC, CC0-1.0 or WTFPL alone, and four need a second licence besides MIT or Apache-2.0: BSD-3-Clause (matchit), Unicode-3.0 (unicode-ident), Unicode-DFS-2016 (ruff_unicode_names2) and PSF-2.0 (libcst) |
| unicorn | 2.1.4 | metadata `BSD License`, no licence file in the wheel. The Unicorn README says that Unicorn is distributed under the free software licence GPLv2 and releases the project under the GPL, and its repository page lists GPL-2.0 (https://github.com/unicorn-engine/unicorn, read with the web tools on 11 Dec 2026). The headers in the wheel (`unicorn/include/unicorn/*.h`, apart from `s390x.h`) say that they are released under LGPL2, and the repository at the tag 2.1.4 holds COPYING.LGPL2 and COPYING_GLIB, both the GNU Library GPL, version 2 (LGPL-2.0). Its folder `glib_compat`, which its README says is based on GLib 2.64.4, holds files under LGPL-2.1-or-later, such as `garray.c` and `gtree.c`, and `glib_compat.c`, under GPL-2.0-or-later, which says that part of its code was lifted from GLib 2.28.0. The library is built from the QEMU code in the repository, whose `qemu/LICENSE` at the tag 2.1.4 releases QEMU as a whole under GPL-2.0, with parts under other licences compatible with it that each file names, and the Tiny Code Generator mostly under BSD or MIT licences (all read with the web tools on 12 Dec 2026). |

The packages are installed into a local environment and not distributed with this repository. The README also needs Python 3.13 (3.13.18 tested), under the Python Software Foundation licence, version 2 (PSF-2.0), with software incorporated into Python under other licences, which its `LICENSE.txt` says are listed with the code that falls under them, and git (2.43.0 tested), under GPL-2.0-only, as the Debian copyright file `/usr/share/doc/git/copyright` gives it (GPL-2) for the main files of git, with parts under other terms that the same file lists, among them BSD-3-Clause, LGPL-2.1-or-later, Expat, Zlib, ISC, Boost, EDL-1.0 and Apache-2.0. They run the scripts and fetch the sources. `make setup` and CI create the environment with `python3 -m venv`, which installs the pip that Python bundles (26.2.2 with Python 3.13.18, MIT). By the rule of the table, comments in the code of pip itself say that code comes from the CPython standard library, under PSF-2.0 (`pip/_internal/locations/base.py` from distutils, `pip/_internal/network/auth.py` from `shutil.which` and `pip/_internal/utils/misc.py` from `os.renames`), from setuptools, under MIT (`pip/_internal/vcs/subversion.py`), from sphinx-theme-builder, under MIT (`pip/_internal/exceptions.py`), and from Flit (`pip/_internal/utils/filesystem.py`), whose author, the file says, agreed to place that code also under the licence of pip (setuptools and sphinx-theme-builder read on PyPI with the web tools on 12 Dec 2026). The packages that pip vendors are under the licence files that its metadata lists, and some of their files state other terms, such as the MIT licence of hatch in its copy of packaging and the PSF licence of `urllib3/util/ssl_match_hostname.py`. The vendored packages were not read file by file, and GNU Make (4.3 tested, GPL-3.0-or-later, as the Debian copyright file `/usr/share/doc/make/copyright` gives it) runs the commands of the Makefile. GNU Make runs each recipe through `/bin/sh`, which is dash on Ubuntu (0.5.12 tested, BSD-3-Clause, with `src/mksignames.c` under GPL-2.0-or-later and `src/bltin/test.c` in the public domain, as `/usr/share/doc/dash/copyright` gives them), which also runs the Debian wrapper `/usr/bin/valgrind`, and the gates run through GNU Bash (5.2.21 tested, GPL-3.0-or-later, with parts under other terms that `/usr/share/doc/bash/copyright` lists, among them the parser that Bison generates, under GPL-3.0-or-later with the Bison exception, code under GPL-2.0-or-later, and `lib/sh/inet_aton.c` under the BSD licence of the University of California, whose advertising clause that file gives as removed (BSD-4-clause-UC there), together with MIT-like terms). None of these is distributed with this repository.

The D3 driver around the function is compiled by the pinned Ubuntu clang 18 and linked by the system linker, GNU ld of binutils 2.42 (GPL-3.0-or-later), against the system C library, glibc 2.39 (LGPL-2.1-or-later for most of the library, with parts under other terms that `/usr/share/doc/libc6/copyright` lists), and the runtime objects of GCC 13.3.0 that clang adds to the link, `crtbegin.o`, `crtend.o` and the static libgcc (GPL-3.0-or-later with the GCC Runtime Library Exception 3.1). The command `clang -###` shows these objects, and the Debian copyright files state the licences: `/usr/share/doc/binutils/copyright`, `/usr/share/doc/libc6/copyright` and `/usr/share/doc/gcc-13-base/copyright`, for the package libgcc-13-dev (read on 11 Dec 2026). The link also names libgcc_s, from the package libgcc-s1 of GCC 14.2.0, with `--as-needed`, and the driver does not need it: `readelf -d` lists libc.so.6 as its only needed library (checked on 12 Dec 2026). None of them is pinned, and none is distributed with this repository.

The continuous integration workflow ([.github/workflows/ci.yml](../.github/workflows/ci.yml)) runs two GitHub actions, each pinned to the commit of a release: actions/checkout v4.4.0 (commit 11d5960a326750d5838078e36cf38b85af677262) and actions/setup-python v5.6.0 (commit a26af69be951a213d495a4c3e4e4022e16d87065). The commits of the two release tags were read with `git ls-remote` on 11 Dec 2026. The README of each project states the MIT licence (https://github.com/actions/checkout and https://github.com/actions/setup-python, read with the web tools on 11 Dec 2026). Each action bundles npm packages and records them with their licences in `.licenses/npm` at the pinned commit, among them before-after-hook 2.2.3 under Apache-2.0 and semver 6.3.1 under ISC in actions/checkout, and tslib 2.6.2 and 1.14.1 under 0BSD in actions/setup-python (the files read at the commit paths with the web tools on 12 Dec 2026). Neither action is distributed with this repository. Mark: **read in part** (the licence sections).

## Architecture and tool manuals (for the primer and the README)

### S7. Arm Cortex-M0+ Technical Reference Manual, r0p1

Arm, ARM DDI 0484C, section 3.3 "Instruction set summary". https://developer.arm.com/documentation/ddi0484/c/Programmers-Model/Instruction-set-summary (served from support.arm.com).

- Opened: 11 Dec 2026, live page in a browser, read again on the same day for the primer.
- Taken: the ARMv6-M instruction set has the 16-bit Thumb instructions of ARMv7-M except CBZ, CBNZ and IT, plus six 32-bit instructions. A conditional branch takes 2 cycles when taken and 1 when not taken (Table 3.1 and its note e). LSLS and MOV take 1 cycle, BX 2 (Table 3.1), with zero wait states.
- Mark: **read in part** (section 3.3).

### S8. Arm Cortex-M4 Technical Reference Manual, r0p1

Arm, ARM DDI 0439B, Errata 01, Table 3-1 "Cortex-M4 instruction set summary". https://documentation-service.arm.com/static/5f19dd5320b7cf4bc524d9ae

- Opened: 11 Dec 2026.
- Taken: the instruction set has IT (If-then-else, 1 cycle). A conditional branch completes in a single cycle when it is not taken (note c).
- Mark: **read in part** (Table 3-1).

### S9. Arm Cortex-M33 Devices Generic User Guide, r1p0

Arm, document 100235_0100_05_en, issue 05, section 4.11.5 "IT". https://documentation-service.arm.com/static/641b2ec1de84571cc27f3ca3

- Opened: 11 Dec 2026. The section on IT read on the live page (https://developer.arm.com/documentation/100235/0100/The-Cortex-M33-Instruction-Set/Branch-and-control-instructions/IT) on the same day.
- Taken: the Cortex-M33 instruction set chapter lists IT among the branch and control instructions (section 4.11.5). IT makes up to four following instructions conditional, and an instruction that writes the PC (among them B, BL, BX, BLX, MOV PC and any LDM, LDR or POP that writes the PC) may only be the last instruction of an IT block.
- Mark: **read in part** (section 4.11.5).

### S10. The RISC-V Instruction Set Manual, Volume I, "Zicond" extension, version 1.0.0

RISC-V International, ISA specifications 20240411, section 11.1 (https://docs.riscv.org/reference/isa/v20240411/unpriv/zicond.html), and 20260120, section 10.1 (https://docs.riscv.org/reference/isa/v20260120/unpriv/zicond.html).

- Opened: 11 Dec 2026.
- Taken: the base RISC-V instruction set lacks conditional arithmetic, conditional select and conditional move (introduction of the 20240411 version). Zicond adds two instructions, `czero.eqz` and `czero.nez`, for branchless conditional operations (20260120 version).
- Mark: **read in part** (the Zicond chapter).

### S11. Valgrind user manual, the core and Memcheck

Valgrind developers, "Using and understanding the Valgrind core", sections 2.4 and 2.7.3. https://valgrind.org/docs/manual/manual-core.html

Valgrind developers, "Memcheck: a memory error detector", sections 4.2.2, 4.5.1 and 4.7. https://valgrind.org/docs/manual/mc-manual.html

- Opened: 11 Dec 2026, the Memcheck chapter read again on the live page on the same day.
- Taken: Memcheck reports "Conditional jump or move depends on uninitialised value(s)" when a program decides on a value that is not defined (4.2.2). It checks definedness when a value is used to form a memory address, when a control-flow decision is made and at a system call. Most low-level operations, such as adds, compute the definedness of their result from that of their operands without a report, and after Memcheck reports an undefined value it regards that value as defined, which avoids long chains of errors (4.5.1). The chapter names a move only in the text of the message of 4.2.2 and does not say when a conditional move is reported. The client request VALGRIND_MAKE_MEM_UNDEFINED marks a memory range as accessible but undefined (4.7). D3 marks the secret this way. Valgrind compares a new error with the errors it has reported and notes a duplicate without showing it again (2.4), and it commons up errors using only the top four function locations of the call stack (2.7.3, option `--num-callers`).
- Mark: **read in part** (sections 2.4, 2.7.3, 4.2.2, 4.5.1 and 4.7).

## Compiler facts

- `__builtin_ct_select`: proposed for Clang in llvm-project pull request 166703 (https://github.com/llvm/llvm-project/pull/166703) and described by Trail of Bits on 2 Dec 2025 (https://blog.trailofbits.com/2025/12/02/introducing-constant-time-support-for-llvm-to-protect-cryptographic-code/), both read with the web tools on 11 Dec 2026. Checked on 10 Dec 2026 with `__has_builtin` in all four tested compilers: not available. **read in part**.
- Clang 23.1.0 release notes (https://releases.llvm.org/23.1.0/tools/clang/docs/ReleaseNotes.html): no constant-time builtin mentioned. Read on 11 Dec 2026 with the web tools, searched for `__builtin_ct_select`, `ct_select` and "constant time". **read in part**.
