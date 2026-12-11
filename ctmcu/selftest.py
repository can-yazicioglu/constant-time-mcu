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
from .functions import BY_NAME, CONTROLS, SELECT_PARAMS, TIER_A, Function, ref_select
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
    bad = [f"{r['compiler']} {r['profile']}: {r['cc1_problems']}" for r in _smoke_cells() if not r["cc1_checked"]]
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


def check_isa_m0plus():
    """An object with Thumb-2 instructions must be refused for Cortex-M0+."""
    m4 = PROFILES["m4"]
    with tempfile.TemporaryDirectory() as tmp:
        obj = Path(tmp) / "it.o"
        build.assemble(m4, ROOT / "controls" / "arm_it.S", obj)
        elf = Path(tmp) / "it.elf"
        build.link(m4, [obj], elf, "ctl_it_select", tmp)
        image = build.read_image(elf, PROFILES["m0plus"])
        d2 = static.analyse_function(PROFILES["m0plus"], image, "ctl_it_select")
    ok = bool(d2["isa_problems"])
    return ok, [] if ok else ["IT block accepted for Cortex-M0+"]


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


def check_globalisel_fallback_seen():
    """The build reads the GlobalISel fallback reports. Kyber's poly.c (pre-fix) built for
    RV64 with -fglobal-isel by the system clang reports a fallback for other functions
    than poly_frommsg, so the list must name some functions and not poly_frommsg."""
    prof = PROFILES["rv64"]
    src_dir = ROOT / "third_party" / "sources" / "kyber-b628ba7" / "ref"
    with tempfile.TemporaryDirectory() as tmp:
        rec = build.compile_c(build.ASSEMBLER, prof, "-O2", src_dir / "poly.c", Path(tmp) / "poly.o",
                              extra=("-fglobal-isel",), includes=(src_dir, cell.RUNTIME_INCLUDE),
                              defines=("KYBER_K=2",), warnings=False)
    fns = rec["globalisel_fallback_functions"]
    ok = bool(fns) and cell.BY_NAME["pqcrystals_kyber512_ref_poly_frommsg"].name not in fns
    return ok, [] if ok else [f"fallback functions read: {fns}"]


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
    .section .note.GNU-stack,"",@progbits
"""


def check_d3_other_errors():
    """A Memcheck error of another kind must make a D3 cell an error, also when the cell
    has a report on the secret: an invalid read with a branch on the secret, the same read
    without a branch, and the branch alone, which must stay flagged. A fatal signal after
    a branch on the secret must make the cell an error as well."""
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
                                 ("tst_branch_crash", [obj], "error"), ("ctl_secret_branch", [ctl], "flagged")):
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
    """D3 must not take Valgrind options from elsewhere. With a suppression of both kinds
    of report in the caller's VALGRIND_OPTS, the branch on the secret must still be
    flagged. With the same suppression in a .valgrindrc of the work directory, which the
    clean environment does not keep out, D3 must refuse to give a verdict."""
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
    bad = [] if r["d3"] == "flagged" else [f"ctl_secret_branch: D3 {r['d3']} with a suppression in VALGRIND_OPTS"]
    if not refused:
        bad.append(f"ctl_secret_branch: D3 {r2['d3'] if r2 else 'error'} with a suppression in .valgrindrc")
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
