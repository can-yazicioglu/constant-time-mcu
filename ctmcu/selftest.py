"""Self-tests of the harness. Each check prints PASS or FAIL and returns a bool.

Run one check: .venv/bin/python -I scripts/ctm.py selftest NAME. The exit code is 0 for
PASS and 1 for FAIL. The gates use these checks directly, and run them again with each planted fault
switched on, where the predicted check must FAIL.
"""
import json
import sys
import tempfile
from pathlib import Path

from . import build, cell, emulate, inputs, native, static, toolchains
from .functions import BY_NAME, CONTROLS, SELECT_PARAMS, TIER_A, Function, Param, ref_select
from .profiles import PROFILES

ROOT = Path(__file__).resolve().parent.parent
EXPECTED = json.loads((ROOT / "config" / "expected_controls.json").read_text())
SMOKE_PROFILES = ("m0plus", "m4", "m33", "rv32imc")


def _controls_for(profile):
    """The controls that run on a profile: all, except those whose expectation names
    other profiles (the IT controls run on the Cortex-M4 and the Cortex-M33 only)."""
    return [c.name for c in CONTROLS
            if profile in EXPECTED["controls"][c.name].get("profiles", EXPECTED["profiles"])]


def _run_controls():
    out = []
    for prof in EXPECTED["profiles"]:
        for name in _controls_for(prof):
            out.append(cell.run({"function": name, "profile": prof}))
    return out


def check_controls_verdicts():
    bad = []
    for r in _run_controls():
        want = EXPECTED["controls"][r["function"]]["d1"]
        if r["d1"] != want:
            bad.append(f"{r['profile']} {r['function']}: {r['d1']} instead of {want}")
    return not bad, bad


def check_controls_outputs():
    bad = []
    for r in _run_controls():
        if r["outputs_checked"] != r["d1_runs"] or r["output_mismatches"] or r["d1_errors"]:
            bad.append(f"{r['profile']} {r['function']}: checked {r['outputs_checked']} of {r['d1_runs']}, "
                       f"mismatches {r['output_mismatches'][:1]}, errors {r['d1_errors'][:1]}")
    return not bad, bad


def check_controls_d2():
    bad = []
    for r in _run_controls():
        exp = EXPECTED["controls"][r["function"]]
        n = len(r["d2_candidates"])
        if "d2_candidates" in exp and n != exp["d2_candidates"]:
            bad.append(f"{r['profile']} {r['function']}: {n} candidates instead of {exp['d2_candidates']}")
        if "d2_candidates_at_least" in exp and n < exp["d2_candidates_at_least"]:
            bad.append(f"{r['profile']} {r['function']}: {n} candidates, fewer than {exp['d2_candidates_at_least']}")
        if not r["consistent"]:
            bad.append(f"{r['profile']} {r['function']}: D1 and D2 disagree ({r['consistency_note']})")
    return not bad, bad


def check_controls_d3():
    bad = []
    prof = PROFILES["x86_64"]
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / "controls.o"
        build.assemble(prof, ROOT / prof.asm_source, obj)
        for name in _controls_for("x86_64"):
            r = native.run_d3(BY_NAME[name], [obj], tmp)
            exp = EXPECTED["controls"][name]
            want = exp["d3_x86_64"]
            if r["d3"] != want or r["d3_output_mismatches"]:
                bad.append(f"{name}: D3 {r['d3']} instead of {want}, output mismatches {r['d3_output_mismatches']}")
            least = exp.get("d3_value_reports_at_least", 0)
            if r["d3_report_counts"]["value"] < least:
                bad.append(f"{name}: {r['d3_report_counts']['value']} value reports, fewer than {least}")
    return not bad, bad


def _smoke_cells():
    out = []
    for comp in toolchains.COMPILERS:
        for prof in SMOKE_PROFILES:
            out.append(cell.run({"function": "ct_sel_and_or", "profile": prof, "compiler": comp,
                                 "level": "-O1", "variant": "plain"}))
    return out


def check_smoke_flags():
    """The real compiler invocation of every smoke cell passes its check. The caller's
    environment must not reach the compilers: with CPATH naming a folder whose stdint.h
    stops any build, a cell must build to the same object code."""
    import os
    bad = [f"{r['compiler']} {r['profile']}: {r['cc1_problems']}" for r in _smoke_cells() if not r["cc1_checked"]]
    spec = {"function": "ct_sel_and_or", "profile": "m0plus", "compiler": "llvm-23.1.7", "level": "-O1",
            "variant": "plain"}
    plain = cell.run(spec)
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "stdint.h").write_text("#error the caller's CPATH reached the compiler\n")
        old = os.environ.get("CPATH")
        os.environ["CPATH"] = tmp
        try:
            other = cell.run(spec)["object_sha256"]
        except build.BuildError as exc:
            other = f"build failed: {str(exc).strip().splitlines()[-1][:120]}"
        finally:
            if old is None:
                os.environ.pop("CPATH", None)
            else:
                os.environ["CPATH"] = old
    if other != plain["object_sha256"]:
        bad.append(f"with CPATH set: {other}")
    return not bad, bad


def check_smoke_outputs():
    bad = []
    for r in _smoke_cells():
        if not r["valid"] or not r["consistent"]:
            bad.append(f"{r['compiler']} {r['profile']}: valid {r['valid']}, consistent {r['consistent']}")
    return not bad, bad


def check_determinism():
    bad = []
    for f in CONTROLS + TIER_A:
        if inputs.generate(f) != inputs.generate(f):
            bad.append(f"inputs of {f.name} differ between two calls")
    spec = {"function": "ct_sel_and_or", "profile": "rv32imc", "compiler": "llvm-23.1.7", "level": "-O2",
            "variant": "plain"}
    a, b = cell.run(spec), cell.run(spec)
    for key in ("object_sha256", "d1", "d1_divergence", "insns_min", "insns_max", "d2_candidates"):
        if a[key] != b[key]:
            bad.append(f"{key} differs between two builds and runs")
    return not bad, bad


def check_it_normalisation_needed():
    """Without the IT normalisation the IT control would be flagged, so the
    normalisation is what makes it clean, not a blind spot of the detector."""
    prof = PROFILES["m4"]
    fn = BY_NAME["ctl_it_select"]
    with tempfile.TemporaryDirectory() as tmp:
        image, _ = cell.build_cell({"function": fn.name, "profile": "m4"}, tmp)
        sym = image.symbols[fn.name]
        raw_traces = []
        for values in inputs.generate(fn)[:4]:
            args, buffers = cell._args_and_buffers(fn, values)
            _, _, trace = emulate.run(prof, image, sym.addr, args, buffers, it_blocks={})
            raw_traces.append(trace)
        differs = any(emulate.first_divergence(raw_traces[0], t) is not None for t in raw_traces[1:])
    return differs, [] if differs else ["raw IT traces do not differ, the normalisation test proves nothing"]


ISA_CALLEE = """    .syntax unified
    .thumb
    .text
/* tst_isa_caller uses only ARMv6-M instructions and calls tst_isa_callee, which selects
   with an IT block that ARMv6-M does not have. */
    .globl tst_isa_caller
    .type tst_isa_caller, %function
    .thumb_func
tst_isa_caller:
    push {r7, lr}
    bl tst_isa_callee
    pop {r7, pc}
    .size tst_isa_caller, . - tst_isa_caller
    .globl tst_isa_callee
    .type tst_isa_callee, %function
    .thumb_func
tst_isa_callee:
    cmp r0, #0
    ite ne
    movne r0, r1
    moveq r0, r2
    bx lr
    .size tst_isa_callee, . - tst_isa_callee
"""


def check_isa_m0plus():
    """An object with Thumb-2 instructions must be refused for Cortex-M0+, also when the
    instructions are in a function that the function under test calls."""
    m4, m0 = PROFILES["m4"], PROFILES["m0plus"]
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / "it.o"
        build.assemble(m4, ROOT / "controls" / "arm_it.S", obj)
        elf = Path(tmp) / "it.elf"
        build.link(m4, [obj], elf, "ctl_it_select", tmp)
        image = build.read_image(elf, m0)
        if not static.analyse_function(m0, image, "ctl_it_select")["isa_problems"]:
            bad.append("IT block accepted for Cortex-M0+")
        asm, obj, elf = Path(tmp) / "callee.S", Path(tmp) / "callee.o", Path(tmp) / "callee.elf"
        asm.write_text(ISA_CALLEE)
        build.assemble(m4, asm, obj)
        build.link(m4, [obj], elf, "tst_isa_caller", tmp)
        image = build.read_image(elf, m0)
        own = static.analyse_function(m0, image, "tst_isa_caller")["isa_problems"]
        reached = static.reachable_functions(m0, image, "tst_isa_caller")
        callees = static.callee_isa_problems(m0, image, reached)
    if own or reached != {"tst_isa_callee"}:
        bad.append(f"caller: own problems {own}, reached {sorted(reached)}")
    elif not any(p.startswith("tst_isa_callee:") for p in callees):
        bad.append("IT block in a called function accepted for Cortex-M0+")
    return not bad, bad


def check_m0_model_runs_it():
    """Unicorn's Cortex-M0 model executes an IT block without a fault, although ARMv6-M
    has no IT instruction. This is why D2 checks the instruction set of Cortex-M0+ cells
    (isa_m0plus). If a later Unicorn faults here, the README statement must change."""
    m4, m0 = PROFILES["m4"], PROFILES["m0plus"]
    fn = BY_NAME["ctl_it_select"]
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / "it.o"
        build.assemble(m4, ROOT / "controls" / "arm_it.S", obj)
        elf = Path(tmp) / "it.elf"
        build.link(m4, [obj], elf, fn.name, tmp)
        image = build.read_image(elf, m0)
        sym = image.symbols[fn.name]
        _, it_blocks = static.whole_text(m0, image)
        bad = []
        for values in inputs.generate(fn):
            args, buffers = cell._args_and_buffers(fn, values)
            try:
                ret, _, _ = emulate.run(m0, image, sym.addr, args, buffers, it_blocks)
            except emulate.EmulationError as exc:
                bad.append(f"fault: {exc}")
                break
            if ret != fn.reference(values)["ret"]:
                bad.append(f"wrong result for {values}")
    return not bad, bad


GIS_CALLEE = """#include <stdint.h>
/* tst_gis_callee holds an asm statement with an operand. Built for RV64 with
   -fglobal-isel by clang 18.1.3, it falls back to SelectionDAG, and its caller does not. */
__attribute__((noinline)) uint32_t tst_gis_callee(uint32_t b)
{
    __asm__("" : "+r"(b));
    return 0u - b;
}

uint32_t tst_gis_caller(uint32_t b)
{
    return tst_gis_callee(b) + 1u;
}
"""


def check_globalisel_fallback_seen():
    """The build reads the GlobalISel fallback reports, and a fallback makes a cell invalid
    also when it is in a function that the cell reaches through a call. Kyber's poly.c
    (pre-fix) built for RV64 with -fglobal-isel by the system clang reports a fallback for
    other functions than poly_frommsg, so the list must name some functions and not
    poly_frommsg. In a small file whose function under test calls a function that falls
    back, the cell must be invalid."""
    prof = PROFILES["rv64"]
    src_dir = ROOT / "third_party" / "sources" / "kyber-b628ba7" / "ref"
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        rec = build.compile_c(build.ASSEMBLER, prof, "-O2", src_dir / "poly.c", Path(tmp) / "poly.o",
                              extra=("-fglobal-isel",), includes=(src_dir, cell.RUNTIME_INCLUDE),
                              defines=("KYBER_K=2",), warnings=False)
        fns = rec["globalisel_fallback_functions"]
        if not fns or cell.BY_NAME["pqcrystals_kyber512_ref_poly_frommsg"].name in fns:
            bad.append(f"fallback functions read in poly.c: {fns}")
        src, obj, elf = Path(tmp) / "gis_callee.c", Path(tmp) / "gis_callee.o", Path(tmp) / "gis_callee.elf"
        src.write_text(GIS_CALLEE)
        rec = build.compile_c(build.ASSEMBLER, prof, "-O1", src, obj, extra=("-fglobal-isel",), warnings=False)
        build.link(prof, [obj], elf, "tst_gis_caller", tmp)
        image = build.read_image(elf, prof)
        fn = Function("tst_gis_caller", (Param("b", "u32", "secret"),), "u32",
                      lambda v: {"ret": (1 - v["b"]) & 0xFFFFFFFF}, "self-test", "@selftest")
        spec = {"function": fn.name, "profile": "rv64", "compiler": build.ASSEMBLER, "level": "-O1",
                "variant": "plain", "extra": ["-fglobal-isel"]}
        BY_NAME[fn.name] = fn
        try:
            out = cell.evaluate(spec, image, dict(rec))
        finally:
            del BY_NAME[fn.name]
    fns = rec["globalisel_fallback_functions"]
    if "tst_gis_callee" not in fns or "tst_gis_caller" in fns or "tst_gis_callee" not in out["d2_reachable"]:
        bad.append(f"small file: fallback functions {fns}, reached {out['d2_reachable']}")
    elif not out["globalisel_fallback"] or cell.validity(out):
        bad.append("a fallback in a called function leaves the cell valid")
    return not bad, bad


def check_undecodable_code():
    """An instruction that Capstone cannot decode must make the cell invalid, or D2 would
    miss everything after it. A Zicond instruction, which Capstone 5 does not decode, is
    followed by a branch on the secret."""
    prof = PROFILES["rv32imc"]
    src = """    .text
    .globl ctl_undecodable
    .type ctl_undecodable, @function
ctl_undecodable:
    .insn r 0x33, 5, 7, a0, a0, a1
    beqz a0, 1f
    li a0, 1
1:
    ret
    .size ctl_undecodable, . - ctl_undecodable
"""
    with tempfile.TemporaryDirectory() as tmp:
        asm = Path(tmp) / "undecodable.S"
        asm.write_text(src)
        obj = Path(tmp) / "undecodable.o"
        build.assemble(prof, asm, obj)
        elf = Path(tmp) / "undecodable.elf"
        build.link(prof, [obj], elf, "ctl_undecodable", tmp)
        image = build.read_image(elf, prof)
        d2 = static.analyse_function(prof, image, "ctl_undecodable")
    ok = any("decoded" in p for p in d2["isa_problems"])
    return ok, [] if ok else [f"undecodable instruction not reported: {d2['isa_problems']}"]


D3_OTHER_ERRORS = """    .intel_syntax noprefix
    .text
/* tst_branch_bad branches on the secret, like ctl_secret_branch, and also reads 4096
   bytes below the stack pointer, which Memcheck reports as an invalid read. */
    .globl tst_branch_bad
    .type tst_branch_bad, @function
tst_branch_bad:
    mov ecx, dword ptr [rsp - 4096]
    test edi, edi
    je 1f
    mov eax, esi
    ret
1:
    mov eax, edx
    ret
    .size tst_branch_bad, . - tst_branch_bad
/* tst_bad selects without a branch, like ctl_branchless_select, with the same read. */
    .globl tst_bad
    .type tst_bad, @function
tst_bad:
    mov ecx, dword ptr [rsp - 4096]
    mov eax, edi
    neg eax
    xor esi, edx
    and esi, eax
    xor esi, edx
    mov eax, esi
    ret
    .size tst_bad, . - tst_bad
/* tst_branch_crash branches on the secret and then stops on an undefined instruction,
   which ends the program with a fatal signal. */
    .globl tst_branch_crash
    .type tst_branch_crash, @function
tst_branch_crash:
    test edi, edi
    je 1f
    mov eax, esi
    ud2
1:
    mov eax, edx
    ud2
    .size tst_branch_crash, . - tst_branch_crash
/* tst_exit3 ends the program with status 3 through the exit_group system call, with no
   report and no fatal signal. */
    .globl tst_exit3
    .type tst_exit3, @function
tst_exit3:
    mov edi, 3
    mov eax, 231
    syscall
    .size tst_exit3, . - tst_exit3
    .section .note.GNU-stack,"",@progbits
"""


def check_d3_other_errors():
    """A Memcheck error of another kind must make a D3 cell an error, also when the cell
    has a report on the secret: an invalid read with a branch on the secret, the same read
    without a branch, and the branch alone, which must stay flagged. A fatal signal after
    a branch on the secret must make the cell an error as well, and so must an exit status
    that does not match the errors, without a report or a fatal signal."""
    prof = PROFILES["x86_64"]
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        asm = Path(tmp) / "d3_other.S"
        asm.write_text(D3_OTHER_ERRORS)
        obj = Path(tmp) / "d3_other.o"
        build.assemble(prof, asm, obj)
        ctl = Path(tmp) / "controls.o"
        build.assemble(prof, ROOT / prof.asm_source, ctl)
        for name, objs, want in (("tst_branch_bad", [obj], "error"), ("tst_bad", [obj], "error"),
                                 ("tst_branch_crash", [obj], "error"), ("tst_exit3", [obj], "error"),
                                 ("ctl_secret_branch", [ctl], "flagged")):
            fn = Function(name, SELECT_PARAMS, "u32", ref_select, "self-test", "@selftest", tier="control")
            r = native.run_d3(fn, objs, tmp)
            record = {"cc1_checked": True, "isa_problems": [], "output_mismatches": 0, "d1": "clean",
                      "outputs_checked": 1, "globalisel_fallback": False, **r}
            if r["d3"] != want or (want != "error" and r["d3_output_mismatches"]):
                bad.append(f"{name}: D3 {r['d3']} instead of {want}, counts {r['d3_report_counts']}, "
                           f"exit {r['d3_exit']}")
            elif want == "error" and cell.validity(record):
                bad.append(f"{name}: a D3 error leaves the cell valid")
    return not bad, bad


def check_d3_clean_environment():
    """D3 must run the pinned Valgrind with its own options only. With a suppression of the
    conditional jump reports and of the value reports of size 8 in the caller's
    VALGRIND_OPTS, the branch on the secret must still be flagged. With the same suppression
    in a .valgrindrc of the work directory, which the clean environment does not keep out,
    D3 must refuse to give a verdict, and so it must when the pinned version is not the one
    that Valgrind reports."""
    import os
    prof = PROFILES["x86_64"]
    with tempfile.TemporaryDirectory() as tmp:
        supp = Path(tmp) / "all.supp"
        supp.write_text("{\n   all_cond\n   Memcheck:Cond\n   fun:*\n}\n{\n   all_value\n   Memcheck:Value8\n   fun:*\n}\n")
        rc_dir = Path(tmp) / "rc"
        rc_dir.mkdir()
        (rc_dir / ".valgrindrc").write_text(f"--suppressions={supp}\n")
        ctl = Path(tmp) / "controls.o"
        build.assemble(prof, ROOT / prof.asm_source, ctl)
        old = os.environ.get("VALGRIND_OPTS")
        os.environ["VALGRIND_OPTS"] = f"--suppressions={supp}"
        try:
            r = native.run_d3(BY_NAME["ctl_secret_branch"], [ctl], tmp)
        finally:
            if old is None:
                os.environ.pop("VALGRIND_OPTS", None)
            else:
                os.environ["VALGRIND_OPTS"] = old
        try:
            r2 = native.run_d3(BY_NAME["ctl_secret_branch"], [ctl], rc_dir)
            refused = False
        except build.BuildError as exc:
            r2, refused = None, "Valgrind ran with" in str(exc)
        memcheck = toolchains.tools()["memcheck"]
        pinned = memcheck["version"]
        memcheck["version"] = "valgrind-0.0.0"
        try:
            r3 = native.run_d3(BY_NAME["ctl_secret_branch"], [ctl], tmp)
            version_refused = False
        except build.BuildError as exc:
            r3, version_refused = None, "Valgrind reports" in str(exc)
        finally:
            memcheck["version"] = pinned
    bad = [] if r["d3"] == "flagged" else [f"ctl_secret_branch: D3 {r['d3']} with a suppression in VALGRIND_OPTS"]
    if not refused:
        bad.append(f"ctl_secret_branch: D3 {r2['d3'] if r2 else 'error'} with a suppression in .valgrindrc")
    if not version_refused:
        bad.append(f"ctl_secret_branch: D3 {r3['d3'] if r3 else 'error'} with another pinned Valgrind version")
    return not bad, bad


def check_d3_wrong_outputs():
    """Wrong outputs of the native run under Memcheck must make a cell invalid. tst_wrong
    returns b whatever the bit, so half of its runs give a wrong output."""
    prof = PROFILES["x86_64"]
    src = """    .intel_syntax noprefix
    .text
    .globl tst_wrong
    .type tst_wrong, @function
tst_wrong:
    mov eax, edx
    ret
    .size tst_wrong, . - tst_wrong
    .section .note.GNU-stack,"",@progbits
"""
    with tempfile.TemporaryDirectory() as tmp:
        asm = Path(tmp) / "wrong.S"
        asm.write_text(src)
        obj = Path(tmp) / "wrong.o"
        build.assemble(prof, asm, obj)
        fn = Function("tst_wrong", SELECT_PARAMS, "u32", ref_select, "self-test", "@selftest", tier="control")
        r = native.run_d3(fn, [obj], tmp)
    record = {"cc1_checked": True, "isa_problems": [], "output_mismatches": 0, "d1": "clean", "outputs_checked": 1,
              "globalisel_fallback": False, **r}
    ok = r["d3_output_mismatches"] > 0 and not cell.validity(record)
    return ok, [] if ok else [f"tst_wrong: {r['d3_output_mismatches']} wrong outputs, valid {cell.validity(record)}"]


def check_literal_pool():
    """A literal pool inside Arm code must not be decoded as instructions. This cell has
    one right after the function (found in the first matrix run)."""
    spec = {"function": "ct_csubq", "profile": "m0plus", "compiler": "llvm-23.1.7", "level": "-O2",
            "variant": "plain", "extra": []}
    r = cell.run(spec)
    ok = not r["d2_calls"] and r["consistent"]
    return ok, [] if ok else [f"D2 reports calls {r['d2_calls']} in a function without calls"]


CHECKS = {
    "controls_verdicts": check_controls_verdicts,
    "controls_outputs": check_controls_outputs,
    "controls_d2": check_controls_d2,
    "controls_d3": check_controls_d3,
    "smoke_flags": check_smoke_flags,
    "smoke_outputs": check_smoke_outputs,
    "determinism": check_determinism,
    "it_normalisation_needed": check_it_normalisation_needed,
    "isa_m0plus": check_isa_m0plus,
    "m0_model_runs_it": check_m0_model_runs_it,
    "globalisel_fallback_seen": check_globalisel_fallback_seen,
    "undecodable_code": check_undecodable_code,
    "d3_other_errors": check_d3_other_errors,
    "d3_clean_environment": check_d3_clean_environment,
    "d3_wrong_outputs": check_d3_wrong_outputs,
    "literal_pool": check_literal_pool,
}


def main(argv):
    names = argv or list(CHECKS)
    ok_all = True
    for name in names:
        try:
            ok, details = CHECKS[name]()
        except Exception as exc:  # a crash counts as a failure
            ok, details = False, [f"error: {exc!r}"]
        ok_all &= ok
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {details[:3]}" if details else ""))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
