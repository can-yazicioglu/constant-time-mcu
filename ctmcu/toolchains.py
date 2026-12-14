"""Compilers, the flags every cell uses, and the check of the real compiler invocation."""
import hashlib
import json
import shlex
import subprocess
from functools import lru_cache
from pathlib import Path

from .plant import planted

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "toolchains.json"
TOOLCHAINS = ROOT / "third_party" / "toolchains"
LINKER = "/usr/lib/llvm-18/bin/ld.lld"
COMPILERS = ("llvm-15.0.6", "llvm-17.0.6", "ubuntu-clang-18.1.3", "llvm-23.1.7")
LEVELS = ("-O1", "-O2", "-O3", "-Os", "-Oz")

# Flags on every cell, in this order, after the target and CPU flags.
BASE_FLAGS = ("-std=c11", "-ffreestanding", "-fno-stack-protector", "-fno-pic", "-fno-common",
              "-fomit-frame-pointer")

# Driver defaults that differ between versions and are known not to change the code of a
# function: clang 15 passes this to tell LLVM how to report a scalable-vector misuse.
BENIGN_MLLVM = ("-treat-scalable-fixed-error-as-warning",)
FORBIDDEN_PREFIXES = ("-stack-protector", "-fsanitize", "-pic-is-pie", "-pic-level", "-ftrivial-auto-var-init",
                      "-fzero-call-used-regs", "-mbranch-protection", "-fsplit-stack")


def tool_env():
    """The environment of every run of the compilers, the linker, the disassembler and the
    version checks of the compilers and of Valgrind: only PATH, so that no variable of the
    caller's environment, such as CPATH, changes what the tools do. Valgrind itself runs
    with PATH and HOME, to which its Debian wrapper adds LD_LIBRARY_PATH, GLIBCPP_FORCE_NEW
    and GLIBCXX_FORCE_NEW, and dash, the shell that runs the wrapper, adds PWD
    (ctmcu/native.py)."""
    return None if planted("P30") else {"PATH": "/usr/bin:/bin"}


@lru_cache(maxsize=None)
def config():
    return json.loads(CONFIG.read_text())["toolchains"]


@lru_cache(maxsize=None)
def tools():
    """The pinned tools: the linker, the disassembler and the files of Valgrind."""
    return json.loads(CONFIG.read_text())["tools"]


@lru_cache(maxsize=None)
def compiler_path(name):
    tc = config()[name]
    if tc["kind"] == "system":
        return tc["path"]
    return str(TOOLCHAINS / name / "bin" / f"clang-{tc['major']}")


@lru_cache(maxsize=None)
def compiler_sha256(name):
    return hashlib.sha256(Path(compiler_path(name)).read_bytes()).hexdigest()


def headers_sha256(directory):
    """One SHA-256 over the headers at the top level of a compiler's include directory: each
    file name and the SHA-256 of the file, in sorted order. The subdirectories hold wrappers
    for other languages and the headers of runtime libraries. They can differ between
    installations of the same compiler (the Ubuntu runner of CI has other files there), and
    no cell includes them."""
    directory = Path(directory)
    h = hashlib.sha256()
    for f in sorted(p for p in directory.iterdir() if p.is_file()):
        h.update(f"{f.name}\0{hashlib.sha256(f.read_bytes()).hexdigest()}\n".encode())
    return h.hexdigest()


def resource_include(name):
    """The directory of clang's own headers (stdint.h, stddef.h) for a compiler."""
    tc = config()[name]
    base = Path(tc["path"]).parent.parent if tc["kind"] == "system" else TOOLCHAINS / name
    return base / "lib" / "clang" / tc["resource_dir"] / "include"


def pinned_files(names=None):
    """(label, path, SHA-256) for every pinned file: the clang of each LLVM release as
    unpacked, the Ubuntu clang driver with the two libraries it loads, the headers of each
    compiler (one hash over the top-level headers), the linker, the disassembler and the Valgrind
    files that D3 uses. names limits the compilers, the tools are always included."""
    raw = json.loads(CONFIG.read_text())
    out = []
    for name, tc in raw["toolchains"].items():
        if names is not None and name not in names:
            continue
        if tc["kind"] == "system":
            out.append((name, Path(tc["path"]), tc["sha256"]))
            out += [(f"{name} {Path(lib).name}", Path(lib), digest) for lib, digest in tc["libraries"].items()]
        else:
            out.append((name, TOOLCHAINS / name / "bin" / f"clang-{tc['major']}", tc["clang_sha256"]))
        out.append((f"{name} headers", resource_include(name), tc["include_sha256"]))
    out += [(tool, Path(spec["path"]), spec["sha256"]) for tool, spec in raw["tools"].items()]
    return out


def pin_problems(names=None):
    """Labels of pinned files that are missing or whose SHA-256 differs."""
    bad = []
    for label, path, digest in pinned_files(names):
        if not path.exists():
            bad.append(label)
        elif (headers_sha256(path) if path.is_dir() else hashlib.sha256(path.read_bytes()).hexdigest()) != digest:
            bad.append(label)
    return bad


@lru_cache(maxsize=None)
def compiler_version(name):
    out = subprocess.run([compiler_path(name), "--version"], capture_output=True, text=True, check=True,
                         env=tool_env())
    return out.stdout.splitlines()[0].strip()


def cell_flags(profile, level, extra=()):
    """The intended compiler flags of one cell, without input and output files."""
    if planted("P09"):
        level = "-O0"
    tokens = []
    for e in extra:
        tokens += ["-mllvm", e.split(" ", 1)[1]] if e.startswith("-mllvm ") else [e]
    profile_flags = [f for f in profile.extra_flags if not (planted("P20") and f == "-mno-unaligned-access")]
    return ["--target=" + profile.triple, *profile.cpu_flags, level, *BASE_FLAGS, *profile_flags, *tokens]


def real_invocation(compiler, flags, source):
    """The cc1 command line that the driver actually runs, from `-###`."""
    cmd = [compiler_path(compiler), *flags, "-c", str(source), "-o", "/dev/null", "-###"]
    out = subprocess.run(cmd, capture_output=True, text=True, env=tool_env())
    for line in out.stderr.splitlines():
        if '"-cc1"' in line:
            return shlex.split(line)
    raise RuntimeError(f"no cc1 line for {compiler}: {out.stderr[-500:]}")


def mllvm_options(cc1):
    return [cc1[i + 1] for i, a in enumerate(cc1) if a == "-mllvm" and i + 1 < len(cc1)]


def enabled_features(cc1):
    """The target features that the cc1 line switches on ("-target-feature +name"). A feature
    that the line names more than once takes the sign of its last "-target-feature", as cc1
    applies them in order, so "+name" followed by "-name" leaves it off."""
    sign = {}
    for i, a in enumerate(cc1):
        if a == "-target-feature" and i + 1 < len(cc1) and cc1[i + 1][:1] in ("+", "-"):
            sign[cc1[i + 1][1:]] = cc1[i + 1][0]
    return {name for name, s in sign.items() if s == "+"}


def _single(cc1, opt):
    """The value that follows `opt` in the cc1 line, or None when the line holds `opt` other
    than exactly once (cc1 takes the last of repeated options, so a second one could change
    what the first one says)."""
    at = [i for i, a in enumerate(cc1) if a == opt]
    return cc1[at[0] + 1] if len(at) == 1 and at[0] + 1 < len(cc1) else None


def check_real_flags(profile, level, extra, cc1):
    """Compare the real cc1 line with the intended flags. Return (valid, problems).

    The rules are absolute, so a cell is checked on its own and not against other cells.
    """
    problems = []
    levels = [a for a in cc1 if a.startswith("-O")]
    if levels != [level]:
        problems.append(f"optimisation level {levels} instead of {level}")
    if _single(cc1, "-mrelocation-model") != "static":
        problems.append("relocation model is not static")
    if [a for a in cc1 if a.startswith("-mframe-pointer=")] != ["-mframe-pointer=none"]:
        problems.append("frame pointer not omitted")
    for a in cc1:
        if a.startswith(FORBIDDEN_PREFIXES) or (a.startswith("-fcf-protection") and a != "-fcf-protection=none"):
            problems.append(f"unexpected {a}")
    wanted_mllvm = [e.split(" ", 1)[1] for e in extra if e.startswith("-mllvm ")]
    if "-fglobal-isel" in extra:
        wanted_mllvm += ["-global-isel=1", "-global-isel-abort=2"]
    for m in mllvm_options(cc1):
        if m not in wanted_mllvm and m not in BENIGN_MLLVM:
            problems.append(f"unexpected -mllvm {m}")
    for m in wanted_mllvm:
        if m not in mllvm_options(cc1):
            problems.append(f"missing -mllvm {m}")
    if "-fno-vectorize" in extra and "-vectorize-loops" in cc1:
        problems.append("loop vectorisation still on")
    unroll = [a for a in cc1 if a in ("-funroll-loops", "-fno-unroll-loops")]
    if "-fno-unroll-loops" in extra and unroll[-1:] != ["-fno-unroll-loops"]:
        problems.append("loop unrolling still on")
    enabled = enabled_features(cc1)
    missing = sorted(set(profile.features) - enabled)
    unexpected = sorted(enabled - set(profile.features) - set(profile.features_optional))
    if missing:
        problems.append(f"target features missing: {missing}")
    if unexpected:
        problems.append(f"unexpected target features: {unexpected}")
    if profile.arch == "arm":
        cpu = [f for f in profile.cpu_flags if f.startswith("-mcpu=")][0].split("=", 1)[1]
        for opt, val in (("-target-cpu", cpu), ("-target-abi", "aapcs"), ("-mfloat-abi", "soft")):
            if _single(cc1, opt) != val:
                problems.append(f"{opt} is not {val}")
    elif profile.arch == "riscv":
        abi = [f for f in profile.cpu_flags if f.startswith("-mabi=")][0].split("=", 1)[1]
        if _single(cc1, "-target-abi") != abi:
            problems.append(f"-target-abi is not {abi}")
        if _single(cc1, "-msmall-data-limit") != "0":
            problems.append("small data limit is not 0")
    elif profile.arch == "x86":
        if _single(cc1, "-target-cpu") != "x86-64":
            problems.append("-target-cpu is not x86-64")
    return (not problems), problems
