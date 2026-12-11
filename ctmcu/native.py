"""D3, the native cross-check for x86-64 cells. The function runs natively under
Valgrind's memcheck. Secret inputs are marked undefined with the memcheck client
request, so memcheck reports a conditional jump that depends on them, and a memory
address formed from them (S11 sections 4.2.2 and 4.5.1, the ctgrind method of S1
reference 25 and S2). A conditional move on the secret is not reported: memcheck passes
the undefinedness on to the result instead. Any other memcheck error makes the cell an
error, so that a clean verdict never hides one.
"""
import re
import subprocess
from pathlib import Path

from . import build
from .inputs import generate
from .plant import planted

CTYPE = {"u8": "uint8_t", "u16": "uint16_t", "i16": "int16_t", "u32": "uint32_t", "i32": "int32_t",
         "u64": "uint64_t"}
SCALAR = {"u32": "uint32_t", "i32": "int32_t"}
PRINT = {"u8": "%u", "u16": "%u", "i16": "%d", "u32": "%u", "i32": "%d", "u64": "%llu"}
DRIVER_CC = "/usr/lib/llvm-18/bin/clang"


def _driver_source(function, runs):
    lines = ["#include <stdint.h>", "#include <stdio.h>", "#include <valgrind/memcheck.h>", ""]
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


ERR = re.compile(r"(Conditional jump or move depends on uninitialised value|Use of uninitialised value of size)")


def valgrind_version():
    return subprocess.run(["valgrind", "--version"], capture_output=True, text=True, check=True).stdout.strip()


def run_d3(function, objects, workdir):
    """Build the native driver, run it under memcheck, return a record."""
    work = Path(workdir)
    runs = generate(function)
    src = work / f"d3_{function.name}.c"
    src.write_text(_driver_source(function, runs))
    exe = work / f"d3_{function.name}"
    r = subprocess.run([DRIVER_CC, "-O1", "-g", "-w", "-fno-pie", "-no-pie", "-o", str(exe), str(src), *map(str, objects)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise build.BuildError(f"D3 driver build failed: {r.stderr[-1500:]}")
    vg = subprocess.run(["valgrind", "--tool=memcheck", "-q", "--error-exitcode=99", str(exe)],
                        capture_output=True, text=True, timeout=600)
    reports = []
    lines = vg.stderr.splitlines()
    for i, line in enumerate(lines):
        if ERR.search(line):
            where = next((ln for ln in lines[i + 1:i + 3] if " at 0x" in ln or " by 0x" in ln), "")
            # keep the address and the function, drop the process id and the temporary path
            m = re.search(r"(?:at|by) (0x[0-9A-Fa-f]+): (\S+)", where)
            reports.append(f"{ERR.search(line).group(1)} at {m.group(1)} in {m.group(2)}" if m
                           else ERR.search(line).group(1))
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
    # memcheck exits with 99 on any error. An exit without one of the two reports above
    # means an error of another kind, for example an invalid read.
    verdict = "flagged" if reports else ("clean" if vg.returncode == 0 else "error")
    return {
        "d3": verdict,
        "d3_valgrind": valgrind_version(),
        "d3_reports": sorted(set(reports))[:10],
        # every report, by kind: a decision on the secret, or the secret used to form an address
        "d3_report_counts": {"conditional": sum(1 for r in reports if r.startswith("Conditional jump")),
                             "address": sum(1 for r in reports if r.startswith("Use of uninitialised value"))},
        "d3_exit": vg.returncode,
        "d3_output_mismatches": mismatches,
        "d3_runs": len(runs),
    }
