"""D3, the native cross-check for x86-64 cells. The function runs natively under Valgrind's
Memcheck. Secret inputs are marked undefined with the Memcheck client request, the ctgrind
method of S1 reference 25 and S2. Memcheck checks definedness when a value forms a memory
address and when a control-flow decision is made (S11 section 4.5.1). It reports a
conditional jump on the secret as "Conditional jump or move depends on uninitialised
value(s)" (S11 section 4.2.2), and a value formed from the secret that is used as a memory
address or as a jump target as "Use of uninitialised value of size N" (controls
ctl_secret_load and ctl_secret_indirect_jump). A conditional move on the secret gives no
report with Valgrind 3.22.0 (control ctl_cmov_select). S11 names a move only in the text
of the message for a conditional jump and does not say when a conditional move is
reported. It says that most low-level operations, such as adds, compute the definedness of
their result without a report (section 4.5.1). After a report Memcheck regards the value as
defined and tries to avoid reporting errors derived from it again (S11 section 4.5.1). The
place of a report is where Memcheck saw it, at times the call instruction in the caller.
Memcheck writes its errors as XML, and D3 sorts them by kind. Any error of another kind,
such as an invalid read, makes the cell an error, also when the cell has a report, and so
do a fatal signal and an exit status that does not match the errors, so that no verdict
hides one. After a report Valgrind exits with 99 whatever the status of the program, so
there an early exit shows as missing outputs, which make the cell invalid.

Valgrind runs from the pinned paths of config/toolchains.json, in the work directory and
with only PATH and HOME (the work directory) set, so that the caller's VALGRIND_OPTS and
~/.valgrindrc do not apply. The pinned Debian wrapper /usr/bin/valgrind adds three
variables of its own before it starts valgrind.bin: LD_LIBRARY_PATH (/usr/lib/debug),
GLIBCPP_FORCE_NEW and GLIBCXX_FORCE_NEW, and dash, the /bin/sh that runs the wrapper, sets
PWD to the work directory. Its XML must show exactly the options that D3
passed, which also rejects a .valgrindrc in the work directory, and it must report the
pinned version, which it prints in a run with only PATH set. The driver around the function
is built with the system C library, linker and GCC runtime objects (docs/sources.md), which
are not pinned. The function under test is the object of the cell.
"""
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from . import build, toolchains
from .inputs import generate
from .plant import planted

CTYPE = {"u8": "uint8_t", "u16": "uint16_t", "i16": "int16_t", "u32": "uint32_t", "i32": "int32_t",
         "u64": "uint64_t"}
SCALAR = {"u32": "uint32_t", "i32": "int32_t"}
PRINT = {"u8": "%u", "u16": "%u", "i16": "%d", "u32": "%u", "i32": "%d", "u64": "%llu"}
DRIVER_CC = "/usr/lib/llvm-18/bin/clang"


def _driver_source(function, runs):
    lines = ["#include <stdint.h>", "#include <stdio.h>", f'#include "{_tool("memcheck.h")["path"]}"', ""]
    proto = []
    for p in function.params:
        if p.kind == "buf":
            const = "const " if p.direction == "in" else ""
            proto.append(f"{const}{CTYPE[p.elem]} *{p.name}")
        else:
            proto.append(f"{SCALAR[p.kind]} {p.name}")
    ret = "uint32_t" if function.returns != "void" else "void"
    lines.append(f"{ret} {function.name}({', '.join(proto)});")
    for p in function.params:
        if p.kind == "buf":
            rows = ", ".join("{" + ", ".join(str(int(x)) + ("ULL" if p.elem == "u64" else "") for x in r[p.name]) + "}"
                             for r in runs)
            lines.append(f"static const {CTYPE[p.elem]} in_{p.name}[{len(runs)}][{p.count}] = {{{rows}}};")
        else:
            vals = ", ".join(str(int(r[p.name])) for r in runs)
            lines.append(f"static const {SCALAR[p.kind]} in_{p.name}[{len(runs)}] = {{{vals}}};")
    lines += ["", "int main(void)", "{", f"    for (int k = 0; k < {len(runs)}; k++) {{"]
    call_args = []
    for p in function.params:
        if p.kind == "buf":
            lines.append(f"        {CTYPE[p.elem]} {p.name}[{p.count}];")
            lines.append(f"        for (int i = 0; i < {p.count}; i++) {p.name}[i] = in_{p.name}[k][i];")
        else:
            lines.append(f"        {SCALAR[p.kind]} {p.name} = in_{p.name}[k];")
        if p.role == "secret" and not planted("P17"):
            lines.append(f"        VALGRIND_MAKE_MEM_UNDEFINED(&{p.name}, sizeof({p.name}));")
        call_args.append(p.name)
    if function.returns != "void":
        lines.append(f"        uint32_t ret = {function.name}({', '.join(call_args)});")
        lines.append("        VALGRIND_MAKE_MEM_DEFINED(&ret, sizeof(ret));")
        lines.append('        printf("ret %u\\n", ret);')
    else:
        lines.append(f"        {function.name}({', '.join(call_args)});")
    for p in function.params:
        if p.kind == "buf" and p.direction in ("out", "inout"):
            lines.append(f"        VALGRIND_MAKE_MEM_DEFINED({p.name}, sizeof({p.name}));")
            fmt = PRINT[p.elem]
            cast = "(unsigned long long)" if p.elem == "u64" else ""
            lines.append(f'        printf("{p.name}");')
            lines.append(f'        for (int i = 0; i < {p.count}; i++) printf(" {fmt}", {cast}{p.name}[i]);')
            lines.append('        printf("\\n");')
    lines += ["    }", "    return 0;", "}", ""]
    return "\n".join(lines)


# Memcheck's XML names of the two kinds that D3 reports
KINDS = {"UninitCondition": "conditional", "UninitValue": "value"}


def sort_errors(errors):
    """The Memcheck errors as reports of a kind of KINDS and as errors of other kinds, each
    with the message as Memcheck gives it, the address and the function."""
    reports, others = [], []
    for kind, what, ip, fn in errors:
        (reports if kind in KINDS else others).append((KINDS.get(kind), f"{what} at {ip} in {fn}"))
    return reports, others


def report_counts(reports, others):
    """Every report, by kind: a conditional jump on the secret, a value formed from the
    secret used as an address or a jump target, and errors of any other kind."""
    return {"conditional": sum(1 for k, _ in reports if k == "conditional"),
            "value": sum(1 for k, _ in reports if k == "value"), "other": len(others)}


def _tool(name):
    return toolchains.tools()[name]


def valgrind_version():
    return subprocess.run([_tool("valgrind")["path"], "--version"], capture_output=True, text=True,
                          check=True, env=toolchains.tool_env()).stdout.strip()


def _xml(xml_path):
    """The errors in Memcheck's XML output as (kind, message, address, function), in the
    order Memcheck reported them, the options that Valgrind ran with, and whether the
    program ended on a fatal signal. Valgrind shows a repeated error once, and it compares
    only the top four frames of the call stack (S11, core manual sections 2.4 and 2.7.3),
    so a repeated error is one entry."""
    root = ET.parse(xml_path).getroot()
    errors = []
    for e in root.iter("error"):
        what = e.findtext("what") or e.findtext("xwhat/text") or ""
        frame = e.find("stack/frame")
        ip = frame.findtext("ip") if frame is not None else "?"
        fn = (frame.findtext("fn") if frame is not None else None) or "???"
        errors.append((e.findtext("kind"), what, ip, fn))
    options = [a.text for a in root.findall("args/vargv/arg")]
    return errors, options, root.find("fatal_signal") is not None


def run_d3(function, objects, workdir):
    """Build the native driver, run it under memcheck, return a record."""
    work = Path(workdir)
    runs = generate(function)
    src = work / f"d3_{function.name}.c"
    src.write_text(_driver_source(function, runs))
    exe = work / f"d3_{function.name}"
    r = subprocess.run([DRIVER_CC, "-O1", "-g", "-w", "-fno-pie", "-no-pie", "-o", str(exe), str(src), *map(str, objects)],
                       capture_output=True, text=True, env=toolchains.tool_env())
    if r.returncode != 0:
        raise build.BuildError(f"D3 driver build failed: {r.stderr[-1500:]}")
    version = valgrind_version()
    if version != _tool("memcheck")["version"] and not planted("P31"):
        raise build.BuildError(f"Valgrind reports {version}, pinned is {_tool('memcheck')['version']}")
    xml_path = work / f"d3_{function.name}.xml"
    options = ["--tool=memcheck", "-q", "--error-exitcode=99", "--xml=yes", f"--xml-file={xml_path}"]
    env = None if planted("P25") else {"PATH": "/usr/bin:/bin", "HOME": str(work)}
    vg = subprocess.run([_tool("valgrind")["path"], *options, str(exe)], capture_output=True, text=True,
                        timeout=600, cwd=work, env=env)
    errors, ran_with, fatal = _xml(xml_path)
    if ran_with != options and not planted("P25") and not planted("P26"):
        raise build.BuildError(f"Valgrind ran with {ran_with}, not with {options}")
    reports, others = sort_errors(errors)
    outputs = vg.stdout.splitlines()
    mismatches = 0
    idx = 0
    for values in runs:
        ref = function.reference(values)
        if function.returns != "void":
            if idx >= len(outputs) or outputs[idx] != f"ret {ref['ret'] & 0xFFFFFFFF}":
                mismatches += 1
            idx += 1
        for p in function.params:
            if p.kind == "buf" and p.direction in ("out", "inout"):
                want = p.name + "".join(f" {int(x) & ((1 << 64) - 1) if p.elem == 'u64' else int(x)}" for x in ref[p.name])
                if idx >= len(outputs) or outputs[idx] != want:
                    mismatches += 1
                idx += 1
    if reports and planted("P33"):
        mismatches = 0
    # With --error-exitcode=99 Valgrind exits with 99 when Memcheck found an error, whatever
    # the status of the program, and otherwise with the status of the program, which the
    # driver makes 0. An error of another kind makes the cell an error, and so do a fatal
    # signal and any other exit status. A fatal signal also ends Valgrind on that signal, so
    # its exit status never matches either.
    exit_ok = (vg.returncode == (99 if errors else 0) or planted("P28")) and not fatal
    if others and not planted("P22"):
        verdict = "error"
    elif not exit_ok and (not reports or not planted("P23")):
        verdict = "error"
    elif reports:
        verdict = "flagged"
    else:
        verdict = "clean"
    return {
        "d3": verdict,
        "d3_valgrind": version,
        "d3_reports": sorted({text for _, text in reports})[:10],
        "d3_report_counts": report_counts(reports, others),
        "d3_other_errors": sorted({text for _, text in others})[:10],
        "d3_fatal_signal": fatal,
        "d3_exit": vg.returncode,
        "d3_output_mismatches": mismatches,
        "d3_runs": len(runs),
    }
