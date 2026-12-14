"""Compile, assemble and link one cell, and read the linked ELF."""
import hashlib
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from elftools.elf.elffile import ELFFile

from . import toolchains
from .plant import planted
from .profiles import PROFILES

ROOT = Path(__file__).resolve().parent.parent
LINKER_SCRIPT = ROOT / "config" / "ld" / "cell.ld"
RUNTIME_SRC = ROOT / "runtime" / "rt.c"
ASSEMBLER = "ubuntu-clang-18.1.3"   # controls and the runtime are built by one fixed compiler


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class BuildError(Exception):
    pass


def _run(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=cwd, env=toolchains.tool_env())
    return r.returncode, r.stdout, r.stderr


FALLBACK = re.compile(r"Instruction selection used fallback path for (\S+)")


def fallback_functions(stderr):
    """Functions for which GlobalISel gave up and SelectionDAG built the code instead,
    from the warnings that clang prints with -fglobal-isel."""
    if planted("P19"):
        return []
    return sorted(set(FALLBACK.findall(stderr)))


def compile_c(compiler, profile, level, src, out, extra=(), includes=(), defines=(), warnings=True):
    """Compile one C file. Returns a record with the flags, the real cc1 line and its check.

    warnings=True turns warnings into errors (the corpus). warnings=False keeps the default
    warnings without making them errors (third-party files). Warnings are never switched
    off, because the GlobalISel fallback report is a warning."""
    flags = toolchains.cell_flags(profile, level, extra)
    flags += [f"-I{i}" for i in includes] + [f"-D{d}" for d in defines]
    if warnings:
        flags += ["-Wall", "-Wextra", "-Werror"]
    cc1 = toolchains.real_invocation(compiler, flags, src)
    valid, problems = toolchains.check_real_flags(profile, level, extra, cc1)
    code, _, err = _run([toolchains.compiler_path(compiler), *flags, "-c", src, "-o", out])
    if code != 0:
        raise BuildError(f"compile failed ({compiler}, {profile.name}, {level}): {err[-2000:]}")
    return {
        "compiler": compiler,
        "flags": flags,
        "cc1_checked": valid,
        "cc1_problems": problems,
        "cc1_codegen": [a for a in cc1 if not a.startswith(("/", "-main-file-name", "-fdebug-compilation-dir",
                                                              "-fcoverage-compilation-dir", "-resource-dir",
                                                              "-internal-isystem", "-internal-externc-isystem"))
                        and "/" not in a],
        "globalisel_fallback_functions": fallback_functions(err),
        "stderr": err.strip()[-500:],
        "object_sha256": sha256_file(out),
    }


def assemble(profile, src, out):
    flags = ["--target=" + profile.triple, *profile.cpu_flags]
    code, _, err = _run([toolchains.compiler_path(ASSEMBLER), *flags, "-c", src, "-o", out])
    if code != 0:
        raise BuildError(f"assemble failed ({profile.name}): {err[-2000:]}")
    return sha256_file(out)


def build_runtime(profile, workdir):
    out = Path(workdir) / f"rt-{profile.name}.o"
    if not out.exists():
        flags = ["--target=" + profile.triple, *profile.cpu_flags, "-O1", *toolchains.BASE_FLAGS,
                 *profile.extra_flags, "-fno-builtin", "-Wall", "-Wextra", "-Werror"]
        code, _, err = _run([toolchains.compiler_path(ASSEMBLER), *flags, "-c", RUNTIME_SRC, "-o", out])
        if code != 0:
            raise BuildError(f"runtime build failed ({profile.name}): {err[-2000:]}")
    return out


UNDEF = re.compile(r"undefined symbol: (\S+)")


def runtime_sha256(profile, workdir):
    return sha256_file(build_runtime(profile, workdir))


def link(profile, objects, out, entry, workdir):
    rt = build_runtime(profile, workdir)
    cmd = [toolchains.LINKER, "-T", LINKER_SCRIPT, "-e", entry, "-o", out, *objects, rt]
    code, _, err = _run(cmd)
    if code != 0:
        missing = sorted(set(UNDEF.findall(err)))
        raise BuildError(f"link failed ({profile.name}), undefined: {missing}: {err[-1500:]}")
    return out


@dataclass
class Symbol:
    name: str
    addr: int        # without the Thumb bit
    size: int
    kind: str


@dataclass
class Image:
    path: Path
    segments: list   # (vaddr, bytes, memsz)
    symbols: dict    # name to Symbol
    text_start: int
    text_bytes: bytes
    data_ranges: list  # (start, end) of data inside .text, from the $d mapping symbols

    def code(self, sym):
        off = sym.addr - self.text_start
        return self.text_bytes[off: off + sym.size]

    def symbol_at(self, addr):
        for s in self.symbols.values():
            if s.kind == "STT_FUNC" and s.addr <= addr < s.addr + s.size:
                return s.name
        return None


def mapping_kind(name):
    """The kind of a mapping symbol, or None for any other name: the Arm and AArch64 $d, $t,
    $a and $x, also with a suffix such as $d.1, and the RISC-V $x that names the instruction
    set, such as $xrv32i2p1_m2p0, which clang 23.1.7 writes at each function."""
    if name.startswith("$xrv"):
        return "x"
    return name[1] if name[:2] in ("$d", "$t", "$a", "$x") and (len(name) == 2 or name[2] == ".") else None


def read_image(path, profile):
    with open(path, "rb") as f:
        elf = ELFFile(f)
        segments = []
        for seg in elf.iter_segments():
            if seg["p_type"] == "PT_LOAD":
                segments.append((seg["p_vaddr"], seg.data(), seg["p_memsz"]))
        symbols = {}
        marks = []
        symtab = elf.get_section_by_name(".symtab")
        for s in symtab.iter_symbols():
            if mapping_kind(s.name):
                marks.append((s["st_value"], mapping_kind(s.name)))
            kind = s["st_info"]["type"]
            if kind in ("STT_FUNC", "STT_OBJECT") and s.name:
                addr = s["st_value"]
                if profile.thumb and kind == "STT_FUNC":
                    addr &= ~1
                # Local symbols of different objects can share a name (the machine outliner
                # names its functions OUTLINED_FUNCTION_0 in every object). The second one
                # gets its address appended, so that each name stands for one function.
                name = s.name
                if name in symbols and symbols[name].addr != addr:
                    name = f"{s.name}@{addr:#x}"
                symbols[name] = Symbol(name, addr, s["st_size"], kind)
        text = elf.get_section_by_name(".text")
        end = text["sh_addr"] + text["sh_size"]
        marks.sort()
        data_ranges = []
        for i, (addr, kind) in enumerate(marks):
            if kind == "d" and text["sh_addr"] <= addr < end:
                stop = marks[i + 1][0] if i + 1 < len(marks) else end
                data_ranges.append((addr, min(stop, end)))
        if planted("P13"):
            data_ranges = []
        return Image(Path(path), segments, symbols, text["sh_addr"], text.data(), data_ranges)


def object_function_size(obj_path, name, profile):
    """Size of a function in the object file, as the compiler emitted it."""
    with open(obj_path, "rb") as f:
        elf = ELFFile(f)
        for s in elf.get_section_by_name(".symtab").iter_symbols():
            if s.name == name and s["st_info"]["type"] == "STT_FUNC":
                return s["st_size"]
    return None


def profile(name):
    return PROFILES[name]
