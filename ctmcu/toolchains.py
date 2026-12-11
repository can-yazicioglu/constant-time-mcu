"""Compilers, the flags every cell uses, and the check of the real compiler invocation."""
import hashlib
import json
import re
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


@lru_cache(maxsize=None)
def config():
    return json.loads(CONFIG.read_text())["toolchains"]


@lru_cache(maxsize=None)
def compiler_path(name):
    tc = config()[name]
    if tc["kind"] == "system":
        return tc["path"]
    return str(TOOLCHAINS / name / "bin" / f"clang-{tc['major']}")


@lru_cache(maxsize=None)
def compiler_sha256(name):
    return hashlib.sha256(Path(compiler_path(name)).read_bytes()).hexdigest()


def pinned_files(names=None):
    """(label, path, SHA-256) for every pinned binary: the clang of each LLVM release as
    unpacked, the Ubuntu clang driver with the two libraries it loads, the linker and the
    disassembler. names limits the compilers, the tools are always included."""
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
    out += [(tool, Path(spec["path"]), spec["sha256"]) for tool, spec in raw["tools"].items()]
    return out


def pin_problems(names=None):
    """Labels of pinned binaries that are missing or whose SHA-256 differs."""
    bad = []
    for label, path, digest in pinned_files(names):
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            bad.append(label)
    return bad


@lru_cache(maxsize=None)
def compiler_version(name):
    out = subprocess.run([compiler_path(name), "--version"], capture_output=True, text=True, check=True)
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
    out = subprocess.run(cmd, capture_output=True, text=True)
    for line in out.stderr.splitlines():
        if '"-cc1"' in line:
            return shlex.split(line)
    raise RuntimeError(f"no cc1 line for {compiler}: {out.stderr[-500:]}")


def mllvm_options(cc1):
    return [cc1[i + 1] for i, a in enumerate(cc1) if a == "-mllvm" and i + 1 < len(cc1)]


def enabled_features(cc1):
    """The target features that the cc1 line switches on ("-target-feature +name")."""
    return {cc1[i + 1][1:] for i, a in enumerate(cc1)
            if a == "-target-feature" and i + 1 < len(cc1) and cc1[i + 1].startswith("+")}


def check_real_flags(profile, level, extra, cc1):
    """Compare the real cc1 line with the intended flags. Return (valid, problems).

    The rules are absolute, so a cell is checked on its own and not against other cells.
    """
    problems = []
    levels = [a for a in cc1 if re.fullmatch(r"-O[0-3sz]?", a)]
    if levels != [level]:
        problems.append(f"optimisation level {levels} instead of {level}")
    if "-mrelocation-model" not in cc1 or cc1[cc1.index("-mrelocation-model") + 1] != "static":
        problems.append("relocation model is not static")
    if "-mframe-pointer=none" not in cc1:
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
    if "-fno-unroll-loops" in extra and "-fno-unroll-loops" not in cc1:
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
            if opt not in cc1 or cc1[cc1.index(opt) + 1] != val:
                problems.append(f"{opt} is not {val}")
    elif profile.arch == "riscv":
        abi = [f for f in profile.cpu_flags if f.startswith("-mabi=")][0].split("=", 1)[1]
        if "-target-abi" not in cc1 or cc1[cc1.index("-target-abi") + 1] != abi:
            problems.append(f"-target-abi is not {abi}")
        if "-msmall-data-limit" not in cc1 or cc1[cc1.index("-msmall-data-limit") + 1] != "0":
            problems.append("small data limit is not 0")
    elif profile.arch == "x86":
        if "-target-cpu" not in cc1 or cc1[cc1.index("-target-cpu") + 1] != "x86-64":
            problems.append("-target-cpu is not x86-64")
    return (not problems), problems
