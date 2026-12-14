"""Unit tests of harness parts that the controls do not reach: D2 on IT blocks, calls and
tail calls and its classification of every kind of branch, also calls through any register,
the classification of the whole text after an instruction that Capstone cannot decode, the
D1 and D2 consistency rule, the output check of input, output and in-out buffers, the error
of a run that does not return, D1 and D3 using every run, the secrets that the D3 driver marks
undefined, the pairs of control and profile
that the control self-tests run and that each of their checks judges, the clauses of the self-tests that no planted fault reaches,
the self-tests of Unicorn and of the smoke cells, which no planted fault makes fail, the
sixteen smoke cells that each smoke self-test judges, the keys that the determinism self-test compares,
the functions that a cell reaches through calls and branches that leave it, the instruction
set and GlobalISel rules over every one of them, the exit status of D3, the mapping
symbols, the core models of Unicorn, the sorting of Memcheck errors by kind, a cell with
faulting runs, the case cell over all its files, the order in which `cell.run` merges D3 and judges a cell,
the fixed tool paths, the environment of the build, check and version runs, of the
disassembler and of Valgrind, the variants that only the Tier A functions have, the command line of `scripts/ctm.py disasm` (the options it takes, the
error of a failed build, a missing compiler or missing sources), the planted faults that
gate 1 must name and the sign, its own, that a caught recompute fault must print, the GlobalISel fallback reader, the target feature check, each rule of the check of the real invocation, also against an option given twice, a level of any spelling, the last sign of a target feature and the last unrolling option, the pin
check, the instruction set checks, each clause of the validity rule and the input
enumeration with its limit for small secret domains.

The byte strings were assembled with the system clang 18 and linked at 0x10000. The
disassembly that llvm-objdump gives for them is in the comments."""
from collections import namedtuple
from pathlib import Path

from ctmcu import build, cell, inputs, static, toolchains
from ctmcu.functions import BY_NAME
from ctmcu.profiles import BUF_BASE, PROFILES

Insn = namedtuple("Insn", "address mnemonic op_str size")

# f at 0x10000 (28 bytes), g at 0x1001c (2 bytes), Thumb:
#   it eq / popeq {r4, pc} / it ne / bicne r0, r1 / ite eq / bfieq r0, r1, #0, #1 /
#   ldrne.w pc, [r0] / it ne / blne g / b.w g    and g: bx lr
THUMB = bytes.fromhex("08bf10bd18bf88430cbf61f30000d0f800f018bf00f002f800f000b87047")
# f at 0x10000 (18 bytes), g at 0x10012 (2 bytes), RV32IMC:
#   c.beqz a0, 0x10006 / jal t0, g / jal ra, g / jal ra, g / j g    and g: ret
RISCV = bytes.fromhex("19c1ef020001ef00c000ef0080006f0040008280")


def _image(code, f_size, g_addr, g_size):
    symbols = {"f": build.Symbol("f", 0x10000, f_size, "STT_FUNC"),
               "g": build.Symbol("g", g_addr, g_size, "STT_FUNC")}
    return build.Image(Path("test.elf"), [(0x10000, code, len(code))], symbols, 0x10000, code, [])


def _kinds(profile, code):
    insns = static.disassemble(profile, code, 0x10000)
    items, blocks = static.classify(profile, insns)
    return {i["addr"]: i["kind"] for i in items}, blocks


def test_it_block_members_that_write_pc_are_branches():
    kinds, blocks = _kinds(PROFILES["m4"], THUMB)
    assert kinds[0x10002] == "cond_branch"      # popeq {r4, pc}, a conditional return
    assert kinds[0x10006] == "predicated"       # bicne is not a branch
    assert kinds[0x1000a] == "predicated"       # bfieq is not a branch
    assert kinds[0x1000e] == "cond_branch"      # ldrne pc, [r0]
    assert kinds[0x10014] == "cond_branch"      # blne g, a conditional call
    assert blocks == {0x10000: [0x10002], 0x10004: [0x10006], 0x10008: [0x1000a, 0x1000e], 0x10012: [0x10014]}


def test_condition_suffix_is_stripped_only_inside_it_blocks():
    m4 = PROFILES["m4"]
    seq = [Insn(0x10000, "itt", "eq", 2), Insn(0x10002, "moveq", "pc, r0", 2), Insn(0x10004, "bxeq", "lr", 2),
           Insn(0x10006, "pop", "{r4, pc}", 2), Insn(0x10008, "bls", "#0x10000", 2)]
    items, _ = static.classify(m4, seq)
    kinds = {i["addr"]: i["kind"] for i in items}
    assert kinds[0x10002] == "cond_branch" and kinds[0x10004] == "cond_branch"
    assert 0x10006 not in kinds                  # an unconditional return is not a candidate
    assert kinds[0x10008] == "cond_branch"


def test_thumb_calls_and_tail_calls_resolve_to_symbols():
    d2 = static.analyse_function(PROFILES["m4"], _image(THUMB, 28, 0x1001c, 2), "f")
    assert d2["calls"] == ["g"]
    tail = [c for c in d2["candidates"] if c.get("tail")]
    assert [c["addr"] for c in tail] == [0x10018]
    # with two nop in place of the tail call, the conditional call blne g still makes g a callee
    no_tail = THUMB[:24] + bytes.fromhex("00bf00bf") + THUMB[28:]
    d2 = static.analyse_function(PROFILES["m4"], _image(no_tail, 28, 0x1001c, 2), "f")
    assert d2["calls"] == ["g"] and not [c for c in d2["candidates"] if c.get("tail")]


def test_riscv_calls_jal_t0_and_tail_calls():
    rv = PROFILES["rv32imc"]
    kinds, _ = _kinds(rv, RISCV)
    assert kinds[0x10000] == "cond_branch"
    assert kinds[0x10002] == "call"             # jal t0, g, the millicode convention
    assert kinds[0x10006] == "call" and kinds[0x1000a] == "call"
    assert kinds[0x1000e] == "jump"
    d2 = static.analyse_function(rv, _image(RISCV, 18, 0x10012, 2), "f")
    assert d2["calls"] == ["g"]
    targets = {c["addr"]: c["target"] for c in d2["candidates"]}
    assert targets == {0x10000: 0x10006, 0x10002: 0x10012, 0x10006: 0x10012, 0x1000a: 0x10012, 0x1000e: 0x10012}
    assert static.reachable_functions(rv, _image(RISCV, 18, 0x10012, 2), "f") == {"g"}


def test_consistency_needs_a_reachable_callee():
    sym = build.Symbol("f", 0x10000, 0x20, "STT_FUNC")
    d2 = {"candidates": [{"addr": 0x10004}], "calls": ["g"]}
    kinds = {0x10104: "cond_branch"}
    inside_g = {"branch_addr": 0x10104, "branch_symbol": "g"}
    assert cell._consistency(sym, d2, kinds, {"g"}, "violation", inside_g)[0]
    assert cell._consistency(sym, d2, kinds, set(), "violation", inside_g) == (
        False, "traces part at 0x10104 in g, which is not reached through a listed call")
    in_h = {"branch_addr": 0x10104, "branch_symbol": "h"}
    assert not cell._consistency(sym, d2, kinds, {"g"}, "violation", in_h)[0]
    unlisted = {"branch_addr": 0x10008, "branch_symbol": "f"}
    assert not cell._consistency(sym, d2, kinds, {"g"}, "violation", unlisted)[0]
    # inside a reached function the traces must part at a conditional or indirect branch
    for kind in ("call", "jump", None):
        not_a_branch = {} if kind is None else {0x10104: kind}
        assert cell._consistency(sym, d2, not_a_branch, {"g"}, "violation", inside_g) == (
            False, "traces part at 0x10104 in g, not at a conditional or indirect branch")
    assert cell._consistency(sym, d2, {0x10104: "indirect"}, {"g"}, "violation", inside_g)[0]


# Cortex-M4, assembled by the system llvm-mc 18: add pc, r0 / mov pc, r1 / it eq / ldmeq.w r0,
# {r4, pc} / itete ne / addne / addeq / addne / bxeq lr / ittt eq / addeq / addeq / beq.w /
# bx lr
THUMB_PC = bytes.fromhex("87448f4608bf90e8108015bf084410441844704702bf0844104400f020b87047")


def test_pc_writes_and_it_blocks_of_every_length():
    kinds, blocks = _kinds(PROFILES["m4"], THUMB_PC)
    assert kinds == {0x10000: "indirect", 0x10002: "indirect", 0x10004: "it_block", 0x10006: "cond_branch",
                     0x1000a: "it_block", 0x1000c: "predicated", 0x1000e: "predicated", 0x10010: "predicated",
                     0x10012: "cond_branch", 0x10014: "it_block", 0x10016: "predicated", 0x10018: "predicated",
                     0x1001a: "cond_branch"}
    assert blocks == {0x10004: [0x10006], 0x1000a: [0x1000c, 0x1000e, 0x10010, 0x10012],
                      0x10014: [0x10016, 0x10018, 0x1001a]}
    # outside an IT block: ldm.w r0, {r4, pc} / pop.w {r4, pc} / ldm r1!, {r2, r3} / bx lr
    kinds, _ = _kinds(PROFILES["m4"], bytes.fromhex("90e81080bde810800cc97047"))
    assert kinds == {0x10000: "indirect"}
    # ldmdb sp!, {r4, pc}, which counts down from the stack and does not return / ldm.w sp,
    # {r4, pc}, without writeback / ldm.w r0!, {r4, pc} / ldmdb r0, {r4, pc} / ldr pc, [sp],
    # #4, the encoding of pop.w {pc}, which returns / ldr pc, [sp], #8 / ldr pc, [r0], #4 /
    # bx lr
    kinds, _ = _kinds(PROFILES["m4"], bytes.fromhex("3de910809de81080b0e8108010e910805df804fb5df808fb50f804fb7047"))
    assert kinds == {0x10000: "indirect", 0x10004: "indirect", 0x10008: "indirect", 0x1000c: "indirect",
                     0x10014: "indirect", 0x10018: "indirect"}
    # the encoding that Capstone prints as ldm.w sp!, {pc}, which counts up from the stack with
    # writeback and which D2 treats like pop (with more registers Capstone prints it as pop) /
    # ldmdb sp!, {pc} / bx lr
    kinds, _ = _kinds(PROFILES["m4"], bytes.fromhex("bde800803de900807047"))
    assert kinds == {0x10004: "indirect"}


def test_calls_through_any_register_are_indirect():
    # blx sb / blx sl / blx fp / blx ip / blx r3 / bx lr: Capstone names r9 to r12 sb, sl,
    # fp and ip
    kinds, _ = _kinds(PROFILES["m4"], bytes.fromhex("c847d047d847e04798477047"))
    assert kinds == {a: "indirect" for a in range(0x10000, 0x1000a, 2)}
    # Armv8-M: bxns r1 / blxns r1 / bxns lr (a return) / bx lr
    kinds, _ = _kinds(PROFILES["m33"], bytes.fromhex("0c478c4774477047"))
    assert kinds == {0x10000: "indirect", 0x10002: "indirect"}
    # inside IT blocks: it ne / bxnsne lr / it ne / blxnsne r1
    kinds, blocks = _kinds(PROFILES["m33"], bytes.fromhex("18bf744718bf8c47"))
    assert kinds == {0x10000: "it_block", 0x10002: "cond_branch", 0x10004: "it_block", 0x10006: "cond_branch"}
    assert blocks == {0x10000: [0x10002], 0x10004: [0x10006]}


def test_a_call_without_a_target_is_named_by_its_instruction(monkeypatch):
    image = _image(bytes.fromhex("7047"), 2, 0x10002, 0)
    items = [{"addr": 0x10000, "kind": "call", "target": None, "insn": "blx sb"}]
    monkeypatch.setattr(static, "classify", lambda profile, insns: (items, {}))
    assert static.analyse_function(PROFILES["m4"], image, "f")["calls"] == ["blx sb"]


def test_whole_text_goes_on_after_undecodable_code():
    # a Zicond instruction (czero.eqz a0, a0, a1), which Capstone 5 does not decode, before the
    # RV32IMC bytes above: the branches and calls after it are still classified
    rv = PROFILES["rv32imc"]
    code = bytes.fromhex("3355b50e") + RISCV
    image = build.Image(Path("test.elf"), [(0x10000, code, len(code))], {}, 0x10000, code, [])
    kinds, _ = static.whole_text(rv, image)
    assert kinds == {a + 4: k for a, k in _kinds(rv, RISCV)[0].items()}
    assert static.disassemble(rv, code, 0x10000) == []
    # the length of an undecodable instruction is read from its first halfword
    for profile, code, length in ((rv, "3355b50e", 4), (rv, "0100", 2), (PROFILES["m4"], "00f0", 4),
                                  (PROFILES["m4"], "7047", 2), (PROFILES["x86_64"], "0f0b", 1)):
        assert static._undecodable_length(profile, bytes.fromhex(code), 0) == length, code


def test_a_run_that_does_not_return_is_an_error(monkeypatch):
    # Thumb b . (a loop that the instruction limit stops) and svc #0 (an exception)
    from ctmcu import emulate
    monkeypatch.setattr(emulate, "MAX_INSNS", 1000)
    for code in ("fee7", "00df7047"):
        image = _image(bytes.fromhex(code), len(code) // 2, 0x10000 + len(code) // 2, 0)
        try:
            emulate.run(PROFILES["m4"], image, 0x10000, [], {}, {}, collect_trace=False)
        except emulate.EmulationError as exc:
            assert str(exc).startswith("did not return"), code
        else:
            raise AssertionError(f"{code}: no error")


def test_each_arm_profile_runs_on_the_model_of_its_core():
    # each Arm profile names the model of its core, which D1 checks. sdiv faults on the
    # Cortex-M0, which has no divide instruction, and runs on the Cortex-M4, uadd8 faults on
    # the Cortex-M3, which has no DSP instructions, and lda, which only Armv8-M has, faults
    # on the Cortex-M4 and runs on the Cortex-M33. cbz and cbnz, which Armv6-M does not have
    # either, run on all three, so D2 checks the instruction set of the Cortex-M0+
    # (isa_m0plus). vadd.f32 runs on the Cortex-M4 and the Cortex-M33, whose FPU for single
    # precision Unicorn turns on, so the cells are built for soft float, and vadd.f64 faults
    # on all three. In its M-class mode Unicorn 2.1.4
    # builds its Cortex-M33 model whatever Cortex-M model is asked for, and D1 refuses to run on a
    # model that the profile does not name.
    import dataclasses

    import unicorn
    from ctmcu import emulate
    from unicorn import arm_const as A
    assert [PROFILES[p].uc_cpu for p in ("m0plus", "m4", "m33")] == [A.UC_CPU_ARM_CORTEX_M0, A.UC_CPU_ARM_CORTEX_M4,
                                                                    A.UC_CPU_ARM_CORTEX_M33]
    sdiv, lda = bytes.fromhex("90fbf1f07047"), bytes.fromhex("d1e8af0f7047")    # each followed by bx lr
    uadd8 = bytes.fromhex("80fa41f07047")
    vadd_f32, vadd_f64 = bytes.fromhex("30ee010a7047"), bytes.fromhex("30ee010b7047")
    cbz, cbnz = bytes.fromhex("00b100bf7047"), bytes.fromhex("00b900bf7047")    # over a nop to bx lr

    def runs(profile, code):
        image = _image(code, len(code), 0x10000 + len(code), 0)
        try:
            emulate.run(profile, image, 0x10000, [("scalar", 6), ("scalar", BUF_BASE)], {}, {}, collect_trace=False)
        except emulate.EmulationError as exc:
            return str(exc)
        return "ran"
    for name, ran in (("m0plus", (False, False, False, False, False, True, True)),
                      ("m4", (True, True, False, True, False, True, True)),
                      ("m33", (True, True, True, True, False, True, True))):
        got = [runs(PROFILES[name], code) for code in (sdiv, uadd8, lda, vadd_f32, vadd_f64, cbz, cbnz)]
        assert [g == "ran" for g in got] == list(ran), (name, got)
        assert not any("CPU model" in g for g in got), (name, got)
    # in the M-class mode every Cortex-M model of Unicorn that is asked for gives the
    # Cortex-M33 model (11), which D1 refuses for every other model
    for cpu in (A.UC_CPU_ARM_CORTEX_M0, A.UC_CPU_ARM_CORTEX_M3, A.UC_CPU_ARM_CORTEX_M4, A.UC_CPU_ARM_CORTEX_M7):
        mclass = dataclasses.replace(PROFILES["m4"], uc_mode=unicorn.UC_MODE_THUMB | unicorn.UC_MODE_MCLASS, uc_cpu=cpu)
        assert runs(mclass, sdiv) == f"Unicorn built the CPU model 11, not {cpu}", cpu
    assert A.UC_CPU_ARM_CORTEX_M33 == 11
    mclass = dataclasses.replace(PROFILES["m33"], uc_mode=unicorn.UC_MODE_THUMB | unicorn.UC_MODE_MCLASS)
    assert runs(mclass, sdiv) == "ran"


def test_expected_controls_hold_what_the_self_tests_check_for_every_control():
    # controls_outputs requires the outputs of every control to match its reference, and
    # controls_d2 requires D1 and D2 to be consistent for every control, which for a control
    # with a violation means that D2 explains the divergence. The expectations must say so.
    import json
    controls = json.loads((Path(cell.ROOT) / "config" / "expected_controls.json").read_text())["controls"]
    assert all(exp["outputs_matches_reference"] is True for exp in controls.values())
    assert all(exp.get("d2_explains_divergence") is True for exp in controls.values() if exp["d1"] == "violation")
    assert {name for name, exp in controls.items() if "d2_explains_divergence" in exp} == \
        {name for name, exp in controls.items() if exp["d1"] == "violation"}


def test_memcheck_errors_count_by_kind():
    # a conditional jump on the secret and a value formed from it are reports of their own
    # kinds, and every other Memcheck error counts apart
    from ctmcu import native
    errors = ([("UninitCondition", "Conditional jump", "0x1", "f")] + [("UninitValue", "Use of value", "0x2", "f")] * 2
              + [("InvalidRead", "Invalid read", "0x3", "f")] * 4)
    reports, others = native.sort_errors(errors)
    assert native.report_counts(reports, others) == {"conditional": 1, "value": 2, "other": 4}
    assert reports[0] == ("conditional", "Conditional jump at 0x1 in f")


def test_a_cell_with_faulting_runs_is_a_d1_error(monkeypatch):
    # when some runs fault and the others complete, the cell is a D1 error and keeps the
    # faults, and when every run completes with the same trace it is clean
    from ctmcu import emulate
    fn = BY_NAME["ct_eq"]
    code = bytes.fromhex("7047")
    image = build.Image(Path("t.elf"), [(0x10000, code, len(code))], {fn.name: build.Symbol(fn.name, 0x10000, 2, "STT_FUNC")},
                        0x10000, code, [])
    calls = []

    def run(profile, image, entry, args, buffers, it_blocks, collect_trace=True):
        calls.append(1)
        if fault and len(calls) % 2 == 0:
            raise emulate.EmulationError("fault")
        return 0, {}, [0x10000]
    monkeypatch.setattr(cell.emulate, "run", run)
    for fault, verdict in ((True, "error"), (False, "clean")):
        calls.clear()
        record = cell.evaluate({"function": fn.name, "profile": "m4"}, image, {})
        assert (record["d1"], bool(record["d1_errors"])) == (verdict, fault), fault


def test_d1_uses_every_run(monkeypatch):
    # D1 gives each run its own inputs, checks the outputs of every run and compares the
    # trace of every run with that of run 0: a trace or an output that differs only in the
    # last run makes a violation between run 0 and that run, or a wrong output of that run,
    # and a D2 candidate that only the last run executes counts as executed
    fn = BY_NAME["ct_eq"]
    code = bytes.fromhex("7047")
    image = build.Image(Path("t.elf"), [(0x10000, code, len(code))], {fn.name: build.Symbol(fn.name, 0x10000, 2, "STT_FUNC")},
                        0x10000, code, [])
    runs = inputs.generate(fn)
    seen, compared = [], []

    def run(profile, image, entry, args, buffers, it_blocks, collect_trace=True):
        seen.append(list(args))
        return 0, {}, [0x10000, 0x10002] if late_trace and len(seen) == len(runs) else [0x10000]

    def compare(fn_, expected, ret, outs, inputs_):
        compared.append(1)
        return ["wrong return value"] if late_output and len(compared) == len(runs) else []
    monkeypatch.setattr(cell.emulate, "run", run)
    monkeypatch.setattr(cell, "_compare", compare)
    # a stand-in candidate of D2 at the address that only the last run executes
    analyse = cell.static.analyse_function
    monkeypatch.setattr(cell.static, "analyse_function", lambda *a: dict(
        analyse(*a), candidates=[{"addr": 0x10002, "insn": "b 0x10000", "kind": "cond_branch"}]))
    assert len(runs) > 4
    for late_trace, late_output in ((False, False), (True, False), (False, True)):
        seen.clear()
        compared.clear()
        record = cell.evaluate({"function": fn.name, "profile": "m4"}, image, {})
        assert seen == [list(cell._args_and_buffers(fn, v)[0]) for v in runs]
        assert record["d1"] == ("violation" if late_trace else "clean")
        assert (record["d1_divergence"] or {}).get("run_pair") == ([0, len(runs) - 1] if late_trace else None)
        assert record["output_mismatches"] == ([f"run {len(runs) - 1}: wrong return value"] if late_output else [])
        assert (record["outputs_checked"], record["d1_runs"]) == (len(runs), len(runs))
        assert record["d2_not_executed"] == ([] if late_trace else ["0x10002 b 0x10000 [cond_branch]"])


def test_d3_runs_every_input_and_checks_every_output(monkeypatch, tmp_path):
    # the D3 driver holds the inputs of every run and loops over all of them, and an output
    # that is missing or wrong only in the last runs counts as wrong
    import types
    from ctmcu import native
    fn = BY_NAME["ct_eq"]
    runs = inputs.generate(fn)
    right = [f"ret {fn.reference(v)['ret'] & 0xFFFFFFFF}" for v in runs]

    def run(cmd, **kw):
        if cmd[0] == native.DRIVER_CC:
            return types.SimpleNamespace(returncode=0, stdout="", stderr="")
        return types.SimpleNamespace(returncode=0, stdout="\n".join(stdout) + "\n", stderr="")
    monkeypatch.setattr(native.subprocess, "run", run)
    monkeypatch.setattr(native, "valgrind_version", lambda: native._tool("memcheck")["version"])
    monkeypatch.setattr(native, "_xml", lambda path: ([], ["--tool=memcheck", "-q", "--error-exitcode=99", "--xml=yes",
                                                           f"--xml-file={path}"], False))
    assert len(runs) > 4
    for stdout, wrong in ((right, 0), (right[:-1] + ["ret 7"], 1), (right[:4], len(runs) - 4)):
        r = native.run_d3(fn, [], tmp_path)
        assert (r["d3"], r["d3_output_mismatches"], r["d3_runs"]) == ("clean", wrong, len(runs))
    src = (tmp_path / f"d3_{fn.name}.c").read_text()
    assert f"for (int k = 0; k < {len(runs)}; k++)" in src
    for p in fn.params:
        values = ", ".join(str(int(v[p.name])) for v in runs)
        assert f"in_{p.name}[{len(runs)}] = {{{values}}};" in src


def test_the_d3_driver_marks_each_secret_undefined():
    # every secret parameter, a scalar or a buffer, and no public one
    from ctmcu import native
    from ctmcu.functions import CONTROLS, TIER_A
    for fn in list(CONTROLS) + list(TIER_A) + [BY_NAME["pqcrystals_kyber512_ref_poly_frommsg"]]:
        src = native._driver_source(fn, inputs.generate(fn)[:2])
        for p in fn.params:
            line = f"VALGRIND_MAKE_MEM_UNDEFINED(&{p.name}, sizeof({p.name}));"
            assert (line in src) == (p.role == "secret"), (fn.name, p.name)


def test_the_control_self_tests_run_each_control_on_its_profiles(monkeypatch):
    # the pairs of control and profile, written out here rather than read from
    # config/expected_controls.json: the three general controls on all six profiles, the two
    # IT controls on the Cortex-M4 and the Cortex-M33, and the three x86-64 controls, which
    # controls_d3 runs under Valgrind with the general ones
    from ctmcu import selftest
    general = ("ctl_secret_branch", "ctl_branchless_select", "ctl_public_branch")
    pairs = [(c, p) for c in general for p in ("m0plus", "m4", "m33", "rv32imc", "rv64", "x86_64")]
    pairs += [(c, p) for c in ("ctl_it_select", "ctl_it_return") for p in ("m4", "m33")]
    pairs += [(c, "x86_64") for c in ("ctl_cmov_select", "ctl_secret_indirect_jump", "ctl_secret_load")]
    ran = []
    monkeypatch.setattr(selftest.cell, "run", lambda spec: ran.append((spec["function"], spec["profile"])) or {})
    selftest._run_controls()
    assert len(pairs) == 25 and sorted(ran) == sorted(pairs)
    assert sorted(selftest._controls_for("x86_64")) == sorted(c for c, p in pairs if p == "x86_64")


def test_the_smoke_self_tests_judge_every_smoke_cell(monkeypatch):
    # the smoke cells are the plain cell of ct_sel_and_or at -O1 of every compiler on the four
    # microcontroller profiles, written out here, and smoke_flags and smoke_outputs fail on a
    # cell that is wrong alone, whichever of the sixteen it is
    from ctmcu import selftest
    comps = ("llvm-15.0.6", "llvm-17.0.6", "ubuntu-clang-18.1.3", "llvm-23.1.7")
    profs = ("m0plus", "m4", "m33", "rv32imc")
    ran = []
    monkeypatch.setattr(selftest.cell, "run", lambda spec: ran.append(spec) or {})
    selftest._smoke_cells()
    assert sorted((s["compiler"], s["profile"]) for s in ran) == sorted((c, p) for c in comps for p in profs)
    assert {(s["function"], s["level"], s["variant"]) for s in ran} == {("ct_sel_and_or", "-O1", "plain")}
    good = [{"compiler": c, "profile": p, "cc1_checked": True, "cc1_problems": [], "valid": True, "consistent": True}
            for c in comps for p in profs]
    # the two builds of smoke_flags with and without CPATH give the same object
    monkeypatch.setattr(selftest.cell, "run", lambda spec: {"object_sha256": "x"})
    monkeypatch.setattr(selftest, "_smoke_cells", lambda: good)
    assert selftest.check_smoke_flags()[0] and selftest.check_smoke_outputs()[0]
    for i in range(len(good)):
        for check, change in ((selftest.check_smoke_flags, {"cc1_checked": False, "cc1_problems": ["-O0"]}),
                              (selftest.check_smoke_outputs, {"valid": False}),
                              (selftest.check_smoke_outputs, {"consistent": False})):
            cells = good[:i] + [dict(good[i], **change)] + good[i + 1:]
            monkeypatch.setattr(selftest, "_smoke_cells", lambda cells=cells: cells)
            assert not check()[0], (i, change)


def test_the_determinism_self_test_compares_every_key_of_the_two_runs(monkeypatch):
    # two builds and runs of the cell that differ in one compared key fail the self-test,
    # which names that key, whichever key it is, and two equal ones pass
    from ctmcu import selftest
    keys = ("object_sha256", "d1", "d1_divergence", "insns_min", "insns_max", "d2_candidates")
    first = {"object_sha256": "ab", "d1": "clean", "d1_divergence": None, "insns_min": 5, "insns_max": 6,
             "d2_candidates": ["0x10 bne 0x20 [cond_branch]"]}
    other = {"object_sha256": "cd", "d1": "violation", "d1_divergence": {"branch_addr": 16}, "insns_min": 4,
             "insns_max": 7, "d2_candidates": []}
    for key in (None,) + keys:
        runs = iter([dict(first), dict(first, **({key: other[key]} if key else {}))])
        monkeypatch.setattr(selftest.cell, "run", lambda spec, runs=runs: next(runs))
        expected = (True, []) if key is None else (False, [f"{key} differs between two builds and runs"])
        assert selftest.check_determinism() == expected, key


def test_each_control_self_test_judges_every_pair(monkeypatch):
    # controls_verdicts, controls_outputs and controls_d2 judge the record of every pair of
    # control and profile that _run_controls gives, and controls_d3 every control of x86-64:
    # one pair or control that is wrong in one way fails its check, whichever it is
    from ctmcu import selftest
    pairs = [(p, c) for p in selftest.EXPECTED["profiles"] for c in selftest._controls_for(p)]
    assert len(pairs) == 25

    def record(p, c, **change):
        exp = selftest.EXPECTED["controls"][c]
        n = exp.get("d2_candidates", exp.get("d2_candidates_at_least", 1))
        return dict({"profile": p, "function": c, "d1": exp["d1"], "d1_runs": 30, "outputs_checked": 30,
                     "output_mismatches": [], "d1_errors": [], "d2_candidates": ["0x10 b 0x20 [cond_branch]"] * n,
                     "consistent": True, "consistency_note": ""}, **change)
    valid = {"cc1_checked": True, "isa_problems": [], "output_mismatches": [], "outputs_checked": 1,
             "globalisel_fallback": False, "d1": "clean", "d1_errors": []}

    def evaluate(source, fn):
        # the three functions of controls_outputs that are judged through cell.evaluate
        if fn.name == "tst_udf_on_bit":
            return dict(valid, d1="error", d1_errors=["run 1: fault"])
        problem = "input buffer a changed" if fn.name == "tst_writes_input" else "buffer out differs"
        return dict(valid, output_mismatches=[f"run 1: {problem}"])
    monkeypatch.setattr(selftest, "_evaluate_m0plus", evaluate)
    checks = {"verdicts": selftest.check_controls_verdicts, "outputs": selftest.check_controls_outputs,
              "d2": selftest.check_controls_d2}
    good = [record(p, c) for p, c in pairs]
    monkeypatch.setattr(selftest, "_run_controls", lambda: good)
    assert all(check()[0] for check in checks.values())
    for i, (p, c) in enumerate(pairs):
        exp = selftest.EXPECTED["controls"][c]
        wrong = [("verdicts", {"d1": "clean" if exp["d1"] == "violation" else "violation"}),
                 ("outputs", {"outputs_checked": 29}), ("outputs", {"output_mismatches": ["run 3: wrong return value"]}),
                 ("outputs", {"d1_errors": ["run 3: fault"]}), ("d2", {"consistent": False})]
        if "d2_candidates" in exp:
            wrong.append(("d2", {"d2_candidates": ["0x10 b 0x20 [cond_branch]"] * (exp["d2_candidates"] + 1)}))
        if exp.get("d2_candidates_at_least", 0) > 0:
            wrong.append(("d2", {"d2_candidates": ["0x10 b 0x20 [cond_branch]"] * (exp["d2_candidates_at_least"] - 1)}))
        for name, change in wrong:
            records = good[:i] + [record(p, c, **change)] + good[i + 1:]
            monkeypatch.setattr(selftest, "_run_controls", lambda records=records: records)
            assert not checks[name]()[0], (p, c, name, change)
    names = selftest._controls_for("x86_64")
    assert len(names) == 6
    monkeypatch.setattr(selftest.build, "assemble", lambda *a: None)

    def d3(wrong=None, change=None):
        def run_d3(fn, objects, work):
            exp = selftest.EXPECTED["controls"][fn.name]
            r = {"d3": exp["d3_x86_64"], "d3_output_mismatches": 0,
                 "d3_report_counts": {"conditional": 0, "value": exp.get("d3_value_reports_at_least", 0), "other": 0}}
            return dict(r, **change(exp)) if fn.name == wrong else r
        return run_d3
    monkeypatch.setattr(selftest.native, "run_d3", d3())
    assert selftest.check_controls_d3()[0]
    for name in names:
        least = selftest.EXPECTED["controls"][name].get("d3_value_reports_at_least", 0)
        changes = [lambda exp: {"d3": "clean" if exp["d3_x86_64"] == "flagged" else "flagged"},
                   lambda exp: {"d3_output_mismatches": 1}]
        if least:
            changes.append(lambda exp: {"d3_report_counts": {"conditional": 0, "value": least - 1, "other": 0}})
        for change in changes:
            monkeypatch.setattr(selftest.native, "run_d3", d3(name, change))
            assert not selftest.check_controls_d3()[0], (name, change(selftest.EXPECTED["controls"][name]))


def test_the_rules_over_reached_functions_read_every_one(monkeypatch):
    # the instruction set problems of the functions that a cell reaches are collected from
    # every one of them: with two reached functions, a problem only in the one whose name
    # sorts last is still found
    problems = {"g": [], "h": ["cbz r0, 0x10 is not in ARMv6-M"]}
    monkeypatch.setattr(static, "analyse_function", lambda profile, image, name: {"isa_problems": problems[name]})
    assert static.callee_isa_problems(PROFILES["m0plus"], None, {"g", "h"}) == ["h: cbz r0, 0x10 is not in ARMv6-M"]
    problems.update(g=["ldr.w r0, [r1] is not in ARMv6-M"])
    assert static.callee_isa_problems(PROFILES["m0plus"], None, {"g", "h"}) == [
        "g: ldr.w r0, [r1] is not in ARMv6-M", "h: cbz r0, 0x10 is not in ARMv6-M"]


def test_a_globalisel_fallback_in_any_reached_function_counts(monkeypatch):
    # a GlobalISel fallback reported for the function under test or for any function that it
    # reaches makes the fallback field true, also in the reached function whose name sorts
    # last, and one in a function that it does not reach does not
    fn = BY_NAME["ct_eq"]
    code = bytes.fromhex("7047")
    image = build.Image(Path("t.elf"), [(0x10000, code, len(code))], {fn.name: build.Symbol(fn.name, 0x10000, 2, "STT_FUNC")},
                        0x10000, code, [])
    monkeypatch.setattr(cell.emulate, "run", lambda *a, **k: (0, {}, [0x10000]))
    monkeypatch.setattr(cell.static, "reachable_functions", lambda *a: {"g", "h"})
    monkeypatch.setattr(cell.static, "callee_isa_problems", lambda *a: [])
    for fallback, found in (([], False), (["g"], True), (["h"], True), (["k"], False), ([fn.name], True)):
        record = cell.evaluate({"function": fn.name, "profile": "m4"}, image, {"globalisel_fallback_functions": fallback})
        assert record["globalisel_fallback"] == found, fallback


def test_the_d3_exit_status_must_match_the_errors(monkeypatch, tmp_path):
    # with --error-exitcode=99 Valgrind exits with 99 when Memcheck reported an error and
    # otherwise with the status of the driver, which is 0: a status of 99 without an error,
    # 0 with an error and any other status make the cell an error, and so does a fatal signal
    import types
    from ctmcu import native
    fn = BY_NAME["ct_eq"]
    right = "".join(f"ret {fn.reference(v)['ret'] & 0xFFFFFFFF}\n" for v in inputs.generate(fn))
    branch = [("UninitCondition", "Conditional jump", "0x1", fn.name)]

    def run(cmd, **kw):
        if cmd[0] == native.DRIVER_CC:
            return types.SimpleNamespace(returncode=0, stdout="", stderr="")
        return types.SimpleNamespace(returncode=status, stdout=right, stderr="")
    monkeypatch.setattr(native.subprocess, "run", run)
    monkeypatch.setattr(native, "valgrind_version", lambda: native._tool("memcheck")["version"])
    for errors, status, fatal, verdict in (([], 0, False, "clean"), ([], 99, False, "error"), ([], 3, False, "error"),
                                           (branch, 99, False, "flagged"), (branch, 0, False, "error"),
                                           (branch, 3, False, "error"), (branch, 99, True, "error")):
        monkeypatch.setattr(native, "_xml", lambda path, e=errors, f=fatal: (e, [
            "--tool=memcheck", "-q", "--error-exitcode=99", "--xml=yes", f"--xml-file={path}"], f))
        r = native.run_d3(fn, [], tmp_path)
        assert (r["d3"], r["d3_output_mismatches"]) == (verdict, 0), (errors, status, fatal)


def test_calls_and_branches_that_leave_a_function_are_followed():
    # f calls g, g calls h, and f leaves to k with a conditional branch, outside an IT block
    # on Thumb. The calls of f are g and k, and f reaches g, h and k.
    #   Thumb:  f: bl g / bne.w k / bx lr   g: bl h / bx lr   h: bx lr   k: bx lr
    #   x86-64: f: call g / jne k / ret     g: call h / ret   h: ret     k: ret
    for prof, code, addrs in (("m4", "00f003f840f00580704700f001f8704770477047", (0x10000, 0x1000a, 0x10010, 0x10012)),
                              ("x86_64", "e8070000000f8508000000c3e801000000c3c3c3", (0x10000, 0x1000c, 0x10012, 0x10013))):
        code = bytes.fromhex(code)
        ends = list(addrs[1:]) + [0x10000 + len(code)]
        symbols = {n: build.Symbol(n, a, e - a, "STT_FUNC") for n, a, e in zip("fghk", addrs, ends)}
        image = build.Image(Path("t.elf"), [(0x10000, code, len(code))], symbols, 0x10000, code, [])
        assert static.analyse_function(PROFILES[prof], image, "f")["calls"] == ["g", "k"], prof
        assert static.reachable_functions(PROFILES[prof], image, "f") == {"g", "h", "k"}, prof


def test_the_self_tests_of_unicorn_and_the_smoke_cells_can_fail(monkeypatch):
    # it_normalisation_needed fails when the raw traces of the IT control do not differ,
    # m0_model_runs_it when the Cortex-M0 model faults or returns a wrong result, and
    # smoke_outputs when a smoke cell is invalid or inconsistent
    from ctmcu import emulate, selftest
    fn = BY_NAME["ctl_it_select"]
    image = build.Image(Path("t.elf"), [(0x10000, b"\x70\x47", 2)], {fn.name: build.Symbol(fn.name, 0x10000, 2, "STT_FUNC")},
                        0x10000, b"\x70\x47", [])
    monkeypatch.setattr(selftest.cell, "build_cell", lambda spec, tmp: (image, {}))
    calls = []

    def run(profile, image, entry, args, buffers, it_blocks, collect_trace=True):
        calls.append(1)
        return 0, {}, [0x10000] * (len(calls) if differ else 1)
    monkeypatch.setattr(selftest.emulate, "run", run)
    for differ in (True, False):
        calls.clear()
        assert selftest.check_it_normalisation_needed()[0] == differ
    monkeypatch.setattr(selftest.build, "assemble", lambda *a, **k: None)
    monkeypatch.setattr(selftest.build, "link", lambda *a, **k: None)
    monkeypatch.setattr(selftest.build, "read_image", lambda *a: image)
    monkeypatch.setattr(selftest.static, "whole_text", lambda *a: ({}, {}))
    want = [fn.reference(v)["ret"] for v in inputs.generate(fn)]

    def m0_run(profile, image, entry, args, buffers, it_blocks, collect_trace=True):
        calls.append(profile.uc_cpu)
        if mode == "fault":
            raise emulate.EmulationError("fault")
        return want[len(calls) - 1] ^ (mode == "wrong"), {}, [0x10000]
    monkeypatch.setattr(selftest.emulate, "run", m0_run)
    from unicorn import arm_const as A
    for mode, ok in (("right", True), ("fault", False), ("wrong", False)):
        calls.clear()
        assert selftest.check_m0_model_runs_it()[0] == ok, mode
        # every run is on the Cortex-M0 model, whose behaviour the self-test is about
        assert calls and set(calls) == {A.UC_CPU_ARM_CORTEX_M0}, mode
    good = {"compiler": "c", "profile": "m4", "valid": True, "consistent": True}
    for bad, ok in (({}, True), ({"valid": False}, False), ({"consistent": False}, False)):
        monkeypatch.setattr(selftest, "_smoke_cells", lambda: [good, dict(good, **bad)])
        assert selftest.check_smoke_outputs()[0] == ok, bad


def test_a_case_cell_is_checked_over_all_its_files(monkeypatch, tmp_path):
    # the Kyber case compiles seven files, and its cell counts as checked only when the real
    # invocation of every one of them passes, with the problems of all of them: no file
    # fails, each file fails alone, and two files fail together
    def compile_c(compiler, prof, level, src, obj, **kw):
        bad = src.name in failing
        return {"object_sha256": src.name, "cc1_checked": not bad, "cc1_problems": [f"-O0 in {src.name}"] if bad else [],
                "globalisel_fallback_functions": []}
    monkeypatch.setattr(cell.build, "compile_c", compile_c)
    monkeypatch.setattr(cell.build, "link", lambda *a, **k: None)
    monkeypatch.setattr(cell.build, "runtime_sha256", lambda *a: "r")
    monkeypatch.setattr(cell.build, "read_image", lambda *a: "image")
    monkeypatch.setattr(cell.build, "object_function_size", lambda *a: 4)
    for failing in [()] + [(name,) for name in cell.KYBER_FILES] + [("poly.c", "verify.c")]:
        _, record = cell.build_cell({"function": "pqcrystals_kyber512_ref_poly_frommsg", "profile": "m4",
                                     "compiler": "llvm-15.0.6", "level": "-O2", "code": "kyber-b628ba7"}, tmp_path)
        assert (record["cc1_checked"], record["cc1_problems"]) == (not failing, sorted(f"-O0 in {n}" for n in failing))
        assert record["objects_sha256"] == list(cell.KYBER_FILES)


def test_mapping_symbols_with_and_without_a_suffix():
    # clang writes the Arm mapping symbols as $d or as $d.1 and so on, and both mark data.
    # On RISC-V clang 23.1.7 writes $x with the instruction set, which marks code
    names = ("$d", "$d.1", "$t", "$t.12", "$a", "$x.3", "$xrv32i2p1_m2p0_c2p0_zmmul1p0_zca1p0", "$xrv64i2p1_m2p0")
    assert [build.mapping_kind(n) for n in names] == ["d", "d", "t", "t", "a", "x", "x", "x"]
    assert [build.mapping_kind(n) for n in ("$data", "$dx", "d", "f", "$e", "$xyz")] == [None] * 6


def test_the_control_self_tests_fail_on_the_clauses_that_no_planted_fault_reaches(monkeypatch):
    # controls_d2 fails on a control in which D1 and D2 disagree, also one without an
    # expected count of candidates, controls_d3 on too few value reports, and
    # controls_outputs on a function whose faulting runs do not make a D1 error
    from ctmcu import selftest
    good = {"profile": "x86_64", "function": "ctl_secret_branch", "d2_candidates": ["0x10 jne 0x20 [cond_branch]"],
            "consistent": True, "consistency_note": "", "d1": "violation"}
    monkeypatch.setattr(selftest, "_run_controls", lambda: [good])
    assert selftest.check_controls_d2()[0]
    monkeypatch.setattr(selftest, "_run_controls", lambda: [dict(good, consistent=False)])
    assert not selftest.check_controls_d2()[0]

    def d3(value):
        def run_d3(fn, objects, work):
            exp = selftest.EXPECTED["controls"][fn.name]
            least = exp.get("d3_value_reports_at_least", 0)
            return {"d3": exp["d3_x86_64"], "d3_output_mismatches": 0,
                    "d3_report_counts": {"conditional": 0, "value": least if value else 0, "other": 0}}
        return run_d3
    monkeypatch.setattr(selftest.build, "assemble", lambda *a: None)
    for value, ok in ((True, True), (False, False)):
        monkeypatch.setattr(selftest.native, "run_d3", d3(value))
        assert selftest.check_controls_d3()[0] == ok, value

    valid = {"cc1_checked": True, "isa_problems": [], "output_mismatches": [], "outputs_checked": 1,
             "globalisel_fallback": False, "d1": "clean", "d1_errors": []}

    def evaluate(errors):
        def run(source, fn):
            if fn.name == "tst_udf_on_bit":
                return dict(valid, d1="error" if errors else "clean", d1_errors=["run 1: fault"] if errors else [])
            problem = "input buffer a changed" if fn.name == "tst_writes_input" else "buffer out differs"
            return dict(valid, output_mismatches=[f"run 1: {problem}"])
        return run
    monkeypatch.setattr(selftest, "_run_controls", lambda: [])
    for errors, ok in ((True, True), (False, False)):
        monkeypatch.setattr(selftest, "_evaluate_m0plus", evaluate(errors))
        assert selftest.check_controls_outputs()[0] == ok, errors


def test_output_check_sees_wrong_output_buffers():
    # an out buffer (ct_frommsg_bits) and an inout buffer (ct_cmov_buf) that differ from the
    # reference in one element
    for name, buf in (("ct_frommsg_bits", "r"), ("ct_cmov_buf", "r")):
        fn = BY_NAME[name]
        values = inputs.generate(fn)[1]
        ref = fn.reference(values)
        outs = {p.name: list(ref[p.name]) if p.direction in ("out", "inout") else list(values[p.name])
                for p in fn.params if p.kind == "buf"}
        ret = ref["ret"] & 0xFFFFFFFF if fn.returns != "void" else None
        assert cell._compare(fn, ref, ret, outs, values) == [], name
        outs[buf][5] ^= 1
        assert cell._compare(fn, ref, ret, outs, values) == [f"buffer {buf} differs"], name


def test_run_judges_a_cell_after_d3(monkeypatch):
    # cell.run must merge D3 into the record before the verdict of validity
    from ctmcu import native
    valid_d1 = {"_objects": [], "cc1_checked": True, "isa_problems": [], "output_mismatches": [], "d1": "clean",
                "outputs_checked": 1, "globalisel_fallback": False}
    monkeypatch.setattr(cell, "build_cell", lambda spec, work: (None, dict(valid_d1)))
    monkeypatch.setattr(cell, "evaluate", lambda spec, image, record: record)
    for d3, mismatches in (("error", 0), ("flagged", 2)):
        monkeypatch.setattr(native, "run_d3", lambda fn, objects, work: {"d3": d3, "d3_output_mismatches": mismatches})
        out = cell.run({"function": "ctl_secret_branch", "profile": "x86_64"}, d3=True)
        assert out["d3"] == d3 and not out["valid"], d3


def test_fixed_tool_paths_are_the_pinned_ones():
    from ctmcu import disasm, native
    assert toolchains.LINKER == toolchains.tools()["ld.lld"]["path"]
    assert disasm.OBJDUMP == toolchains.tools()["llvm-objdump"]["path"]
    assert native.DRIVER_CC == toolchains.config()["ubuntu-clang-18.1.3"]["path"]


def test_disasm_takes_only_the_extra_options_of_the_matrices():
    from ctmcu import disasm
    for flag in ("-DCTM_VARIANT_ASM", "-UCTM_BARRIER32", "-I/tmp", "-isystem/tmp", "-iquote/tmp", "-idirafter/tmp",
                 "-include", "-imacros", "--sysroot=/tmp", "-nostdinc", "-O0", "-fvectorize"):
        assert disasm.unknown_extra([flag]), flag
        assert disasm.unknown_extra(["-fglobal-isel", flag]), flag
    assert disasm.unknown_extra(["-fglobal-isel", "-fno-vectorize", "-fno-unroll-loops",
                                 "-mllvm --x86-cmov-converter=false"]) is None
    assert disasm.extra_options() == ["-fglobal-isel", "-fno-unroll-loops", "-fno-vectorize",
                                      "-mllvm --disable-cgp-select2branch=true", "-mllvm --unswitch-threshold=1",
                                      "-mllvm --x86-cmov-converter=false"]


def test_the_disasm_command_line(monkeypatch, capsys, tmp_path):
    import importlib.util
    from ctmcu import disasm
    from ctmcu.build import BuildError
    spec = importlib.util.spec_from_file_location("ctm", Path(__file__).resolve().parent.parent / "scripts" / "ctm.py")
    ctm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ctm)
    built = []

    def failing(error):
        # stands in for disasm.listing and for cell.build_cell
        def stand_in(spec, *rest):
            built.append(spec)
            raise error
        return stand_in

    # an option that no cell of the matrices uses is refused before anything is built
    monkeypatch.setattr(disasm, "listing", failing(AssertionError("built")))
    for flag in ("-isystem/tmp", "-DCTM_VARIANT_ASM", "-Wp,-DCTM_VARIANT_ASM", "-imacros"):
        assert ctm.main(["disasm", "ct_eq", "m4", "llvm-15.0.6", "-O2", "--extra", flag]) == 2
        assert f"not {flag}:" in capsys.readouterr().out
    # so are --code for a function that is not the case and --extra for a control
    assert ctm.main(["disasm", "ct_eq", "m4", "llvm-15.0.6", "-O2", "--code", "kyber-b628ba7"]) == 2
    assert "--code applies to the Kyber function only" in capsys.readouterr().out
    assert ctm.main(["disasm", "ctl_secret_branch", "m4", "llvm-15.0.6", "-O2", "--extra", "-fno-vectorize"]) == 2
    assert "is assembled, so --extra does not apply" in capsys.readouterr().out
    assert built == []
    # a control says that the compiler and the level do not change it
    monkeypatch.setattr(disasm, "listing", lambda spec: ["00010000 <ctl_secret_branch>:"])
    assert ctm.main(["disasm", "ctl_secret_branch", "m4", "llvm-15.0.6", "-O3"]) == 0
    out = capsys.readouterr()
    assert "COMPILER and LEVEL do not change it" in out.err and out.out == "00010000 <ctl_secret_branch>:\n"
    # a failed build prints the lines of the error, at most 20
    lines = "\n".join(f"line {i}" for i in range(30))
    monkeypatch.setattr(disasm, "listing", failing(BuildError("compile failed:\n" + lines)))
    assert ctm.main(["disasm", "ct_eq", "m4", "llvm-15.0.6", "-O2", "--extra", "-fno-vectorize"]) == 2
    out = capsys.readouterr().out
    assert "compile failed:" in out and "line 18" in out and "line 19" not in out
    assert built[-1]["extra"] == ["-fno-vectorize"]
    # a compiler that make setup has not fetched
    monkeypatch.setattr(disasm, "listing", failing(
        FileNotFoundError(2, "No such file or directory", "toolchains/llvm-15.0.6/bin/clang")))
    assert ctm.main(["disasm", "ct_eq", "m4", "llvm-15.0.6", "-O2"]) == 2
    assert "toolchains/llvm-15.0.6/bin/clang is missing, run make setup first" in capsys.readouterr().out
    # Kyber sources that make setup has not fetched, found before the cell is built
    monkeypatch.undo()
    monkeypatch.setattr(disasm, "SOURCES", tmp_path)
    monkeypatch.setattr(disasm.cell, "build_cell", failing(AssertionError("built")))
    assert ctm.main(["disasm", "pqcrystals_kyber512_ref_poly_frommsg", "m4", "llvm-15.0.6", "-O2",
                     "--code", "kyber-b628ba7"]) == 2
    assert f"{tmp_path / 'kyber-b628ba7'} is missing, run make setup first" in capsys.readouterr().out


def test_disasm_names_each_unknown_argument():
    # a misspelt function, profile, compiler, level, variant or code is named, not built
    from ctmcu import disasm
    good = ["ct_eq", "m4", "llvm-15.0.6", "-O2", "asm_barrier"]
    assert disasm.unknown_names(good, None) is None
    for i, (what, wrong) in enumerate((("function", "ct_eqq"), ("profile", "m44"), ("compiler", "llvm-15.0.7"),
                                       ("level", "-O9"), ("variant", "asm_barier"))):
        args = good[:i] + [wrong] + good[i + 1:]
        assert disasm.unknown_names(args, None).startswith(f"unknown {what} {wrong}, known: "), what
    assert disasm.unknown_names(good, "kyber-0000000").startswith("unknown code kyber-0000000, known: ")


def test_assembled_cells_have_no_invocation_to_check():
    # a control is assembled, so its record has no cc1_checked and the rule of the real
    # invocation does not apply to it, while a compiled cell is valid only when it was checked
    record = {"isa_problems": [], "output_mismatches": [], "d1": "clean", "outputs_checked": 1,
              "globalisel_fallback": False}
    assert cell.validity(record) and cell.validity(dict(record, cc1_checked=True))
    assert not cell.validity(dict(record, cc1_checked=False))


def test_only_tier_a_functions_have_variants(tmp_path):
    import pytest
    from ctmcu import disasm
    kyber = "pqcrystals_kyber512_ref_poly_frommsg"
    assert disasm.unknown_names(["ctl_secret_branch", "m4", "llvm-15.0.6", "-O2", "asm_barrier"], None)
    assert disasm.unknown_names([kyber, "x86_64", "ubuntu-clang-18.1.3", "-O3", "flags_gm"], "kyber-b628ba7")
    assert disasm.unknown_names([kyber, "x86_64", "ubuntu-clang-18.1.3", "-O3", "plain"], "kyber-b628ba7") is None
    assert disasm.unknown_names(["ct_eq", "m4", "llvm-15.0.6", "-O2", "asm_barrier"], None) is None
    for function, code in (("ctl_secret_branch", None), (kyber, "kyber-b628ba7")):
        spec = {"function": function, "code": code, "profile": "x86_64", "compiler": "ubuntu-clang-18.1.3",
                "level": "-O2", "variant": "flags_gm", "extra": []}
        with pytest.raises(ValueError, match="built without variants"):
            cell.build_cell(spec, tmp_path)
    assert not list(tmp_path.iterdir())


def test_the_build_runs_have_only_path(monkeypatch, tmp_path):
    # the assembler, the build of the runtime and the linker, without the self-tests that
    # build cells
    import subprocess
    from ctmcu import toolchains
    envs = []

    def run(args, **kw):
        envs.append(kw.get("env"))
        Path(args[args.index("-o") + 1]).write_bytes(b"")
        return subprocess.CompletedProcess(args, 0, stdout="", stderr="")
    monkeypatch.setattr(subprocess, "run", run)
    build.assemble(PROFILES["m4"], tmp_path / "a.S", tmp_path / "a.o")
    build.link(PROFILES["m4"], [tmp_path / "a.o"], tmp_path / "a.elf", "f", tmp_path)
    assert envs == [toolchains.tool_env()] * 3 == [{"PATH": "/usr/bin:/bin"}] * 3


def test_valgrind_runs_in_the_work_directory_with_path_and_home(monkeypatch, tmp_path):
    # D3 builds its driver with only PATH, and runs Valgrind in the work directory with PATH
    # and HOME set to that directory, so that no .valgrindrc in the caller's home applies
    import subprocess
    from ctmcu import native, toolchains
    runs = []

    def run(args, **kw):
        runs.append((args, kw))
        return subprocess.CompletedProcess(args, 0, stdout="", stderr="")
    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(native, "valgrind_version", lambda: native._tool("memcheck")["version"])
    monkeypatch.setattr(native, "_xml", lambda path: ([], ["--tool=memcheck", "-q", "--error-exitcode=99", "--xml=yes",
                                                           f"--xml-file={path}"], False))
    native.run_d3(BY_NAME["ct_eq"], [], tmp_path)
    (cc, cc_kw), (vg, vg_kw) = runs
    assert cc[0] == native.DRIVER_CC and cc_kw["env"] == toolchains.tool_env()
    assert vg[0] == native._tool("valgrind")["path"] and vg_kw["cwd"] == tmp_path
    assert vg_kw["env"] == {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path)}


def test_disasm_runs_the_disassembler_with_only_path(monkeypatch):
    import subprocess
    from ctmcu import disasm, toolchains
    name = cell.BY_NAME["ct_eq"].name

    def build_cell(spec, work):
        (Path(work) / "cell.elf").write_bytes(b"")
        image = build.Image(Path(work) / "cell.elf", [], {name: build.Symbol(name, 0x10000, 2, "STT_FUNC")},
                            0x10000, b"\x70\x47", [])
        return image, {"cc1_checked": True, "cc1_problems": []}
    runs = []

    def run(args, **kw):
        runs.append((args, kw))
        return subprocess.CompletedProcess(args, 0, stdout=f"00010000 <{name}>:\n   10000: bx lr\n", stderr="")
    monkeypatch.setattr(disasm.cell, "build_cell", build_cell)
    monkeypatch.setattr(disasm.subprocess, "run", run)
    spec = {"function": "ct_eq", "profile": "m4", "compiler": "llvm-15.0.6", "level": "-O2", "variant": "plain",
            "extra": []}
    assert disasm.listing(spec) == [f"00010000 <{name}>:", "   10000: bx lr"]
    assert [args[0] for args, _ in runs] == [disasm.OBJDUMP]
    assert runs[0][1]["env"] == toolchains.tool_env() == {"PATH": "/usr/bin:/bin"}


def test_the_check_and_version_runs_have_only_path(monkeypatch):
    # the -### run, the --version runs of the compiler, of Valgrind and of the fetch script,
    # and the refusal of a cell whose real invocation fails the check, also in disasm. The
    # builds themselves are covered by the self-tests smoke_flags and d3_clean_environment.
    import subprocess
    import pytest
    from ctmcu import disasm, native, toolchains
    runs = []

    def run(args, **kw):
        runs.append((args, kw))
        return subprocess.CompletedProcess(args, 0, stdout="valgrind-3.22.0\nclang version 15.0.6\n",
                                           stderr='"/x/clang" "-cc1" "-O2"\n')
    monkeypatch.setattr(subprocess, "run", run)
    assert toolchains.real_invocation("llvm-15.0.6", ["-O2"], "f.c") == ["/x/clang", "-cc1", "-O2"]
    assert toolchains.compiler_version.__wrapped__("llvm-15.0.6") == "valgrind-3.22.0"
    assert native.valgrind_version() == "valgrind-3.22.0\nclang version 15.0.6"
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "fetch_toolchains", Path(__file__).resolve().parent.parent / "scripts" / "fetch_toolchains.py")
    fetch = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fetch)
    assert fetch.describe("clang-15") == "valgrind-3.22.0"
    assert [kw["env"] for _, kw in runs] == [toolchains.tool_env()] * 4 == [{"PATH": "/usr/bin:/bin"}] * 4
    name = cell.BY_NAME["ct_eq"].name
    for record in ({"cc1_checked": False, "cc1_problems": []}, {"cc1_checked": True, "cc1_problems": ["-O0"]}):
        def build_cell(spec, work, record=record):
            image = build.Image(Path(work) / "cell.elf", [], {name: build.Symbol(name, 0x10000, 2, "STT_FUNC")},
                                0x10000, b"\x70\x47", [])
            return image, record
        monkeypatch.setattr(disasm.cell, "build_cell", build_cell)
        with pytest.raises(build.BuildError, match="does not pass the check of this cell"):
            disasm.listing({"function": "ct_eq", "profile": "m4", "compiler": "llvm-15.0.6", "level": "-O2",
                            "variant": "plain", "extra": []})


def _gate_checks():
    import importlib.util
    spec = importlib.util.spec_from_file_location("gate_checks",
                                                  Path(__file__).resolve().parent.parent / "scripts" / "gate_checks.py")
    gates = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gates)
    return gates


def test_gate_1_names_every_planted_fault(monkeypatch, tmp_path):
    import shutil
    import subprocess
    from ctmcu import plant
    gates = _gate_checks()
    assert gates.planted_fault_problems() == []
    # a fault without a prediction, as gate 1 itself sees it with self-tests that catch every fault
    monkeypatch.setattr(gates, "_selftest", lambda names, plant=None: subprocess.CompletedProcess(
        names, 1, stdout=f"FAIL {names[0]}: caught\n", stderr=""))
    assert gates.g1_planted_faults()[0]
    monkeypatch.delitem(gates.PLANTED_PREDICTIONS, "P28")
    assert gates.planted_fault_problems() == ["predicted faults and ctmcu/plant.py differ: ['P28']"]
    assert not gates.g1_planted_faults()[0]
    monkeypatch.undo()
    # a fault that ctmcu/plant.py lists and no code reads
    monkeypatch.setitem(plant.FAULTS, "P99", "a fault that no code reads")
    assert gates.planted_fault_problems() == ["predicted faults and ctmcu/plant.py differ: ['P99']",
                                              "faults in the code and in ctmcu/plant.py differ: ['P99']"]
    monkeypatch.undo()
    # a fault that the code reads and ctmcu/plant.py does not list
    root = Path(__file__).resolve().parent.parent
    for folder in ("ctmcu", "scripts"):
        (tmp_path / folder).mkdir()
        for path in (root / folder).glob("*.py"):
            shutil.copy(path, tmp_path / folder / path.name)
    (tmp_path / "ctmcu" / "extra.py").write_text('from .plant import planted\nREVERSED = planted("P35")\n')
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    assert gates.planted_fault_problems() == ["faults in the code and in ctmcu/plant.py differ: ['P35']"]
    monkeypatch.undo()
    # a recompute fault that no gate plants, and one tied to a check that plants another
    monkeypatch.setitem(gates.GATES, "4", [c for c in gates.GATES["4"] if c.__name__ != "g4_recompute_planted"])
    assert gates.planted_fault_problems() == ["recompute faults that no gate plants: ['P16 (g4_recompute_planted)']"]
    monkeypatch.undo()
    monkeypatch.setitem(gates.RECOMPUTE_FAULTS, "P16", "g3_recompute_planted")
    assert gates.planted_fault_problems() == ["recompute faults that no gate plants: ['P16 (g3_recompute_planted)']"]
    monkeypatch.undo()

    # checks that name the fault only in a comment and in a message and plant another, that
    # pass it to a call that does not plant it, that plant it and return another result, or
    # that do something else before they return the call that plants it
    def names_it():
        # "P16"
        return gates._recompute_caught("P15", "claim rq3_violations_plain shows", 'miscount "P16"')

    def passes_it_on():
        return gates._recompute("P16")

    def returns_another():
        gates._recompute_caught("P16", "claim rq3_violations_plain shows", "miscount")
        return True, "planted miscount P16 caught"

    def does_more():
        gates._recompute = None
        return gates._recompute_caught("P16", "claim rq3_violations_plain shows", "miscount")
    for stand_in in (names_it, passes_it_on, returns_another, does_more):
        monkeypatch.setattr(gates, "g4_recompute_planted", stand_in)
        assert gates.planted_fault_problems() == ["recompute faults that no gate plants: ['P16 (g4_recompute_planted)']"]

    # a docstring before the call that plants the fault does not count as doing more
    def with_a_docstring():
        """Plant P16."""
        return gates._recompute_caught("P16", "claim rq3_violations_plain shows", "miscount")
    monkeypatch.setattr(gates, "g4_recompute_planted", with_a_docstring)
    assert gates.planted_fault_problems() == []


def test_a_recompute_fault_is_caught_only_with_its_sign(monkeypatch):
    # gates 2 to 4 count a planted recompute fault as caught only when the recompute check
    # fails and prints the sign of the table or the claim that the fault changes (R7-6)
    import subprocess
    gates = _gate_checks()
    planted = []
    sign = "claim rq1_reproduced shows"
    for code, out, caught in ((1, f"{sign} 7, the log gives 8\n", True), (1, "docs/results/rq2.md differs\n", False),
                              (0, f"{sign} 7, the log gives 8\n", False)):
        def recompute(check=True, plant=None, code=code, out=out):
            planted.append((check, plant))
            return subprocess.CompletedProcess([], code, stdout=out, stderr="")
        monkeypatch.setattr(gates, "_recompute", recompute)
        assert gates._recompute_caught("P15", sign, "misreading") == (
            caught, "planted misreading P15 " + ("caught" if caught else "NOT caught"))
    assert planted == [(True, "P15")] * 3


def test_each_recompute_fault_prints_a_sign_of_its_own(monkeypatch):
    # with each fault planted, the recompute check fails and prints the sign of the gate check
    # that plants it, and none of the signs of the other two
    gates = _gate_checks()
    signs = {}
    with monkeypatch.context() as m:
        m.setattr(gates, "_recompute_caught", lambda fault, sign, what: signs.update({fault: sign}) or (True, ""))
        for name in gates.RECOMPUTE_FAULTS.values():
            getattr(gates, name)()
    assert sorted(signs) == sorted(gates.RECOMPUTE_FAULTS)
    for fault in signs:
        r = gates._recompute(plant=fault)
        assert r.returncode != 0 and [s in r.stdout for s in signs.values()] == [f == fault for f in signs]


def test_output_check_sees_a_changed_input_buffer():
    fn = BY_NAME["ct_verify"]
    values = inputs.generate(fn)[0]
    ref = fn.reference(values)
    outs = {"a": list(values["a"]), "b": list(values["b"])}
    assert cell._compare(fn, ref, ref["ret"], outs, values) == []
    outs["b"][3] ^= 1
    assert cell._compare(fn, ref, ref["ret"], outs, values) == ["input buffer b changed"]


def test_fallback_reader():
    err = ("clang: warning: -fglobal-isel support for the 'riscv64' architecture is incomplete [-Wglobal-isel]\n"
           "warning: Instruction selection used fallback path for poly_tomsg [-Wbackend-plugin]\n"
           "warning: Instruction selection used fallback path for poly_compress [-Wbackend-plugin]\n")
    assert build.fallback_functions(err) == ["poly_compress", "poly_tomsg"]
    assert build.fallback_functions("") == []


def test_target_feature_check():
    m4 = PROFILES["m4"]

    def cc1(features):
        line = ["-cc1", "-O2", "-mrelocation-model", "static", "-mframe-pointer=none", "-target-cpu", "cortex-m4",
                "-target-abi", "aapcs", "-mfloat-abi", "soft"]
        for f in features:
            line += ["-target-feature", f]
        return line

    good = ["+soft-float", "+soft-float-abi", "+dsp", "+hwdiv", "+strict-align", "-neon"]
    assert toolchains.check_real_flags(m4, "-O2", (), cc1(good)) == (True, [])
    ok, problems = toolchains.check_real_flags(m4, "-O2", (), cc1(good[:-2]))
    assert not ok and problems == ["target features missing: ['strict-align']"]
    ok, problems = toolchains.check_real_flags(m4, "-O2", (), cc1(good + ["+mve"]))
    assert not ok and problems == ["unexpected target features: ['mve']"]


def test_small_secret_domains_are_enumerated():
    runs = inputs.generate(BY_NAME["ct_table_scan"])
    assert {r["idx"] for r in runs} == set(range(16))
    runs = inputs.generate(BY_NAME["ct_decompose_wrap"])
    assert {r["a1"] for r in runs} == set(range(45))
    # the limit is 64 values: a secret with 64 values takes each, one with 65 values does not
    from ctmcu.functions import Function, Param
    for hi, every in ((63, True), (64, False)):
        fn = Function("tst_domain", (Param("s", "u32", "secret", domain=f"range:0:{hi}"),), "u32",
                      lambda v: {"ret": 0}, "test", "@test", tier="control")
        assert ({r["s"] for r in inputs.generate(fn)} == set(range(hi + 1))) == every, hi


def _good_cc1(profile, level="-O2"):
    """A cc1 line that passes every rule of check_real_flags for the profile."""
    line = ["-cc1", level, "-mrelocation-model", "static", "-mframe-pointer=none"]
    if profile.arch == "arm":
        cpu = [f for f in profile.cpu_flags if f.startswith("-mcpu=")][0].split("=", 1)[1]
        line += ["-target-cpu", cpu, "-target-abi", "aapcs", "-mfloat-abi", "soft"]
    elif profile.arch == "riscv":
        abi = [f for f in profile.cpu_flags if f.startswith("-mabi=")][0].split("=", 1)[1]
        line += ["-target-abi", abi, "-msmall-data-limit", "0"]
    else:
        line += ["-target-cpu", "x86-64"]
    for f in profile.features:
        line += ["-target-feature", f"+{f}"]
    return line


def _with(line, old, new):
    return [new if a == old else a for a in line]


def test_each_rule_of_the_invocation_check_can_fail():
    # every rule that the README lists for the check of the real invocation reports a problem
    # when the cc1 line breaks it, and the good line passes
    check = toolchains.check_real_flags
    for name in ("m0plus", "m4", "m33", "rv32imc", "x86_64"):
        p = PROFILES[name]
        good = _good_cc1(p)
        assert check(p, "-O2", (), good) == (True, []), name
        # a second level after the asked one counts as a wrong level as well
        broken = [_with(good, "-O2", "-O0"), good + ["-O0"], _with(good, "static", "pic"),
                  _with(good, "-mframe-pointer=none", "-mframe-pointer=all"), good + ["-fcf-protection=full"],
                  good + ["-mllvm", "-foo"], good + ["-target-feature", "+zicond" if p.arch == "riscv" else "+mve"]]
        # written out here, not read from ctmcu/toolchains.py
        broken += [good + [opt] for opt in ("-stack-protector", "-fsanitize=address", "-pic-is-pie", "-pic-level",
                                            "-ftrivial-auto-var-init=zero", "-fzero-call-used-regs=all",
                                            "-mbranch-protection=standard", "-fsplit-stack")]
        if p.arch == "riscv":
            broken += [good + ["-target-feature", f"+{f}"] for f in ("a", "f", "d", "zicond", "zaamo", "zalrsc")]
        if p.arch == "arm":
            # strict alignment is required on every Arm profile, an FPU is not allowed
            i = good.index("+strict-align")
            no_align = good[:i - 1] + good[i + 1:]
            assert check(p, "-O2", (), no_align)[1] == ["target features missing: ['strict-align']"], name
            broken += [good + ["-target-feature", "+vfp2"]]
        if p.arch == "arm":
            cpu = [f for f in p.cpu_flags if f.startswith("-mcpu=")][0].split("=", 1)[1]
            broken += [_with(good, cpu, "cortex-a53"), _with(good, "aapcs", "apcs-gnu"), _with(good, "soft", "hard")]
        elif p.arch == "riscv":
            abi = [f for f in p.cpu_flags if f.startswith("-mabi=")][0].split("=", 1)[1]
            broken += [_with(good, abi, "ilp32f"), _with(good, "0", "8")]
        else:
            broken += [_with(good, "x86-64", "skylake")]
        # an option that is missing from the line fails as a wrong value does
        missing = ["-mrelocation-model", "-mframe-pointer=none"] + {
            "arm": ["-target-cpu", "-target-abi", "-mfloat-abi"], "riscv": ["-target-abi", "-msmall-data-limit"],
            "x86": ["-target-cpu"]}[p.arch]
        for opt in missing:
            i = good.index(opt)
            broken.append(good[:i] + good[i + (1 if opt.startswith("-mframe-pointer") else 2):])
        # an option given a second time, with another value or the same one, fails too, as cc1
        # takes the last of repeated options
        again = [["-mrelocation-model", "pic"], ["-mframe-pointer=all"], ["-mrelocation-model", "static"]] + {
            "arm": [["-target-cpu", "cortex-m7"], ["-target-abi", "apcs-gnu"], ["-mfloat-abi", "hard"]],
            "riscv": [["-target-abi", "ilp32f"], ["-msmall-data-limit", "8"]],
            "x86": [["-target-cpu", "skylake"]]}[p.arch]
        broken += [good + a for a in again]
        # a level of any spelling counts, so -Og or -Ofast after the asked level fails as well
        broken += [good + ["-Og"], good + ["-Ofast"]]
        for line in broken:
            assert not check(p, "-O2", (), line)[0], (name, line)
        # cc1 takes the last sign of a target feature: a required feature that a later
        # "-target-feature" turns off is missing, one turned off before it is turned on is not,
        # and a feature that the profile does not allow passes when a later one turns it off
        for f in p.features:
            off = good + ["-target-feature", f"-{f}"]
            assert check(p, "-O2", (), off)[1] == [f"target features missing: ['{f}']"], (name, f)
            on_again = good[:2] + ["-target-feature", f"-{f}"] + good[2:]
            assert check(p, "-O2", (), on_again) == (True, []), (name, f)
        other = "zicond" if p.arch == "riscv" else "mve"
        assert check(p, "-O2", (), good + ["-target-feature", f"+{other}", "-target-feature", f"-{other}"]) == (True, []), name
    p = PROFILES["x86_64"]
    good = _good_cc1(p)
    assert not check(p, "-O2", ("-mllvm -x86-cmov-converter=false",), good)[0]       # missing -mllvm
    assert not check(p, "-O2", ("-fno-vectorize",), good + ["-vectorize-loops"])[0]
    assert not check(p, "-O2", ("-fno-unroll-loops",), good)[0]
    assert check(p, "-O2", ("-fno-unroll-loops",), good + ["-fno-unroll-loops"]) == (True, [])
    # cc1 takes the last of -funroll-loops and -fno-unroll-loops
    assert not check(p, "-O2", ("-fno-unroll-loops",), good + ["-fno-unroll-loops", "-funroll-loops"])[0]
    assert check(p, "-O2", ("-fno-unroll-loops",), good + ["-funroll-loops", "-fno-unroll-loops"]) == (True, [])
    # -fglobal-isel asks for both of its -mllvm options, a line that lacks either fails, and
    # neither passes when the cell does not ask for -fglobal-isel
    gis = good + ["-mllvm", "-global-isel=1", "-mllvm", "-global-isel-abort=2"]
    assert check(p, "-O2", ("-fglobal-isel",), gis) == (True, [])
    for opt in ("-global-isel=1", "-global-isel-abort=2"):
        i = gis.index(opt)
        assert not check(p, "-O2", ("-fglobal-isel",), gis[:i - 1] + gis[i + 1:])[0], opt
        assert not check(p, "-O2", (), good + ["-mllvm", opt])[0], opt
    # the one -mllvm option that the check lets pass without being asked for
    assert toolchains.BENIGN_MLLVM == ("-treat-scalable-fixed-error-as-warning",)


def test_pin_check_reports_changed_and_missing_files(tmp_path, monkeypatch):
    import hashlib
    f = tmp_path / "tool"
    f.write_bytes(b"pinned")
    headers = tmp_path / "include"
    headers.mkdir()
    (headers / "stdint.h").write_text("/* pinned */\n")
    pins = [("same", f, hashlib.sha256(b"pinned").hexdigest()), ("changed", f, "0" * 64),
            ("missing", tmp_path / "none", "0" * 64), ("headers", headers, toolchains.headers_sha256(headers)),
            ("changed headers", headers, "0" * 64)]
    monkeypatch.setattr(toolchains, "pinned_files", lambda names=None: pins)
    assert toolchains.pin_problems() == ["changed", "missing", "changed headers"]


def test_pinned_files_cover_the_whole_configuration():
    import json
    raw = json.loads(toolchains.CONFIG.read_text())
    pins = toolchains.pinned_files()
    digests = {d for _, _, d in pins}
    want = 0
    for tc in raw["toolchains"].values():
        assert tc["include_sha256"] in digests
        if tc["kind"] == "system":
            assert tc["sha256"] in digests and set(tc["libraries"].values()) <= digests
            want += 2 + len(tc["libraries"])
        else:
            assert tc["clang_sha256"] in digests
            want += 2
    assert {spec["sha256"] for spec in raw["tools"].values()} <= digests
    assert len(pins) == want + len(raw["tools"])


# lr.w a0, (a1) / sc.w a2, a3, (a1) / amoadd.w a0, a1, (a2) / c.flw fa0, 0(a1) / c.add a0, a1 /
# fence / c.jr ra, assembled by the system clang 18 for rv32imafc
RV_OUTSIDE = bytes.fromhex("2fa505102fa6d5182f25b60088612e950f00f00f8280")
# c.flw fa0, 0(a1) / fadd.s fa0, fa1, fa2 / c.fsw fa0, 0(a1) / fmv.w.x fa0, a0 / c.fld fa1, 8(a1) /
# c.jr ra, assembled by the system clang 18 for rv32imafdc
RV_FLOAT = bytes.fromhex("886153f5c50088e1530505f08c258280")
# ldr.w r0, [r1] / cbz r0, 0x1000a / cbnz r1, 0x1000a / adds r0, r0, r1 / bx lr, assembled for the
# Cortex-M4
THUMB2 = bytes.fromhex("d1f8000008b101b940187047")


def test_instruction_set_checks():
    rv = static.disassemble(PROFILES["rv32imc"], RV_OUTSIDE, 0x10000)
    found = [p.split()[1] for p in static.isa_problems(PROFILES["rv32imc"], rv)]
    assert found == ["lr.w", "sc.w", "amoadd.w", "c.flw"]
    fl = static.disassemble(PROFILES["rv32imc"], RV_FLOAT, 0x10000)
    found = [p.split()[1] for p in static.isa_problems(PROFILES["rv32imc"], fl)]
    assert found == ["c.flw", "fadd.s", "c.fsw", "fmv.w.x", "c.fld"]
    th = static.disassemble(PROFILES["m0plus"], THUMB2, 0x10000)
    assert [p.split()[1] for p in static.isa_problems(PROFILES["m0plus"], th)] == ["ldr.w", "cbz", "cbnz"]
    # bxns lr / blxns r1, which Capstone decodes also for the Cortex-M0+
    ns = static.disassemble(PROFILES["m0plus"], bytes.fromhex("74478c47"), 0x10000)
    assert [p.split()[1] for p in static.isa_problems(PROFILES["m0plus"], ns)] == ["bxns", "blxns"]


def test_validity_needs_every_clause():
    good = {"cc1_checked": True, "isa_problems": [], "output_mismatches": [], "d1": "clean", "outputs_checked": 30,
            "globalisel_fallback": False, "d3": "flagged", "d3_output_mismatches": 0}
    assert cell.validity(good)
    for change in ({"cc1_checked": False}, {"isa_problems": ["0x10000 it eq"]}, {"output_mismatches": ["ret 1"]},
                   {"d1": "error"}, {"outputs_checked": 0}, {"globalisel_fallback": True}, {"d3": "error"},
                   {"d3_output_mismatches": 3}):
        assert not cell.validity(dict(good, **change)), change


# One function per architecture, assembled by the system clang 18. RV32IMC: beq, bne, blt, bge,
# bltu, bgeu, beqz, bnez, bgez, bltz, blez, bgtz, c.beqz, c.bnez, jalr t0, jr t0, ret.
RV_BRANCHES = bytes.fromhex("6300b5006310b5006340b5006350b5006360b5006370b500638002006390020063d0020063c00200"
                            "635050006340500001c101e1e78002006780020067800000")
# x86-64: je, jne, jb, ja, jl, jg, js, jrcxz, loop, loope, loopne, cmovne, sete, call rel, call rax,
# jmp rax, ret.
X86_BRANCHES = bytes.fromhex("74237521721f771d7c1b7f197817e315e213e111e00f0f45c10f94c0e804000000ffd0ffe0c3")
# Cortex-M4: beq, bne.w, cbz, cbnz, bx r3, blx r2, tbb [r0, r1], ldr pc, [r0], bx lr.
THUMB_BRANCHES = bytes.fromhex("09d040f0088030b129b918479047d0e801f0d0f800f07047")
# f then g, linked at 0x10000. Cortex-M4: bl g, tbh [r0, r1, lsl #1], it eq, bxeq r3, bx lr, and g at
# 0x1000e: bx lr. RV32IMC: c.jal g, c.jalr t0, c.jr t0, ret, and g at 0x10008: ret. x86-64: test edi,
# edi, jmp g (a tail call), and g at 0x10004: ret.
THUMB_MORE = bytes.fromhex("00f005f8d0e811f008bf184770477047")
RV_MORE = bytes.fromhex("21208292828282808280")
X86_TAIL = bytes.fromhex("85ffeb00c3")


def test_every_kind_of_branch_is_a_candidate():
    # the conditional branches, indirect jumps, calls and tail calls of the byte strings above,
    # which D2 must list, written out here
    want = {"rv32imc": (RV_BRANCHES, ["cond_branch"] * 14 + ["indirect", "indirect", None]),
            "x86_64": (X86_BRANCHES, ["cond_branch"] * 11 + ["conditional_select"] * 2
                       + ["call", "indirect", "indirect", None]),
            "m4": (THUMB_BRANCHES, ["cond_branch"] * 4 + ["indirect"] * 4 + [None])}
    for name, (code, kinds) in want.items():
        insns = static.disassemble(PROFILES[name], code, 0x10000)
        items, _ = static.classify(PROFILES[name], insns)
        got = {i["addr"]: i["kind"] for i in items}
        assert [got.get(i.address) for i in insns] == kinds, name
    # direct calls, tbh, a branch inside an IT block, the compressed RISC-V jumps and a tail call
    more = {"m4": (THUMB_MORE, 14, 0x1000e, 2, ["call", "indirect", "cond_branch"], []),
            "rv32imc": (RV_MORE, 8, 0x10008, 2, ["call", "indirect", "indirect"], []),
            "x86_64": (X86_TAIL, 4, 0x10004, 1, ["call"], [0x10002])}
    for name, (code, f_size, g_addr, g_size, kinds, tail) in more.items():
        d2 = static.analyse_function(PROFILES[name], _image(code, f_size, g_addr, g_size), "f")
        assert [c["kind"] for c in d2["candidates"]] == kinds, name
        assert [c["addr"] for c in d2["candidates"] if c.get("tail")] == tail, name
        assert d2["calls"] == ["g"], name

