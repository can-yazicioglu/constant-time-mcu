"""Disassembly of one linked cell, for reading and for docs/primer-listings.txt."""
import subprocess
import tempfile
from pathlib import Path

from . import build, cell, toolchains
from .profiles import PROFILES

OBJDUMP = "/usr/lib/llvm-18/bin/llvm-objdump"
# the Kyber sources that make setup fetches, one folder per commit
SOURCES = cell.ROOT / "third_party" / "sources"


def unknown_names(args, code):
    """A message for the first name of a disasm call that does not exist, or None."""
    from .toolchains import LEVELS, config
    names = [("function", args[0], cell.BY_NAME), ("profile", args[1], PROFILES), ("compiler", args[2], config()),
             ("level", args[3], LEVELS)]
    for what, name, known in names:
        if name not in known:
            return f"unknown {what} {name}, known: {', '.join(sorted(known))}"
    if len(args) == 5 and args[4] not in cell.VARIANT_DEFINES:
        return f"unknown variant {args[4]}, known: {', '.join(sorted(cell.VARIANT_DEFINES))}"
    if len(args) == 5 and args[4] != "plain" and cell.BY_NAME[args[0]].tier != "A":
        return f"{args[0]} is built without variants, leave out {args[4]}"
    if code is not None and code not in ("kyber-b628ba7", "kyber-9b8d306"):
        return f"unknown code {code}, known: kyber-b628ba7, kyber-9b8d306"
    return None


def extra_options():
    """The compiler options that cells of the three matrices add to their level."""
    from .matrix import case_specs, rq2_specs, rq3_specs
    return sorted({flag for specs in (rq2_specs, case_specs, rq3_specs) for spec in specs()
                   for flag in spec.get("extra") or []})


def unknown_extra(extra):
    """A message for the first option of `--extra` that no cell of the matrices uses, or
    None. Such options, for example defines, include paths or another level, would change
    the code that the variant and the level of the cell set. An option that the matrices use
    is taken for any cell, also one that no matrix builds with it."""
    known = extra_options()
    for flag in extra:
        if flag not in known:
            return f"--extra takes only the options that cells of the matrices use, not {flag}: {', '.join(known)}"
    return None


def unused_options(function, code, extra):
    """A message when `--code` or `--extra` is given for a function that does not use it, or
    None: `--code` names the Kyber commit of the case, and a control is assembled, without
    compiler options."""
    tier = cell.BY_NAME[function].tier
    if code is not None and tier != "case":
        return f"--code applies to the Kyber function only, not to {function}"
    if extra and tier == "control":
        return f"{function} is assembled, so --extra does not apply"
    return None


def needs_code(function):
    """True for a function that is built from the fetched Kyber sources, which need the
    commit as `code` in the cell specification."""
    return cell.BY_NAME[function].tier == "case"


def listing(spec):
    """Build the cell of `spec` and return the disassembly of its function as lines. A cell
    whose real compiler invocation does not pass the check of the cell, for example because
    an extra option changes the level, is refused. A compiler or Kyber sources that make
    setup has not fetched raise FileNotFoundError with the missing path."""
    if spec.get("code") and not (SOURCES / spec["code"]).is_dir():
        raise FileNotFoundError(2, "No such file or directory", str(SOURCES / spec["code"]))
    prof = PROFILES[spec["profile"]]
    with tempfile.TemporaryDirectory() as tmp:
        image, record = cell.build_cell(spec, tmp)
        if not record.get("cc1_checked", True) or record.get("cc1_problems"):
            raise build.BuildError("the real compiler invocation does not pass the check of this cell: "
                                   + "; ".join(record.get("cc1_problems") or ["not checked"]))
        sym = image.symbols[cell.BY_NAME[spec["function"]].name]
        elf = next(Path(tmp).glob("*.elf"))
        # The linked image carries no build attributes, so name the target for the disassembler.
        target = [f"--triple={prof.triple}"] + [f.replace("-mcpu=", "--mcpu=") for f in prof.cpu_flags
                                                if f.startswith("-mcpu=")]
        r = subprocess.run([OBJDUMP, "-d", "--no-show-raw-insn", *target, f"--start-address={sym.addr:#x}",
                            f"--stop-address={sym.addr + sym.size:#x}", str(elf)],
                           capture_output=True, text=True, check=True, env=toolchains.tool_env())
    return [ln.rstrip() for ln in r.stdout.splitlines()
            if ln.strip() and not ln.startswith(("/", "Disassembly of section")) and "file format" not in ln
            and not ln.split(" ", 1)[-1].startswith("<.L")]
