"""D2, the static detector. Disassembles with Capstone and lists every instruction that can
make control flow depend on data: conditional branches, IT blocks and the instructions
they predicate (Arm), indirect jumps and calls, tail calls included. It also checks that a
Cortex-M0+ cell uses only ARMv6-M instructions and that an RV32IMC cell uses no atomic or
floating point instruction, because the emulator does not enforce either, and that every
code byte of the function was decoded. Capstone 5 does not decode Zicond, so a Zicond
instruction fails the last check. D2 takes literal pools from the compiler's $d mapping
symbols and leaves them out of the disassembly and of that check, so code that a compiler
marked as data would escape both. Every cell here carries the compiler's own symbols.
"""
import capstone

from .plant import planted

ARM_CONDS = ("eq", "ne", "cs", "hs", "cc", "lo", "mi", "pl", "vs", "vc", "hi", "ls", "ge", "lt", "gt", "le", "al")
ARM_COND_BRANCH = {"b" + c for c in ARM_CONDS if c != "al"} | {"cbz", "cbnz"}
# Instructions that always write the program counter.
ARM_JUMPS = {"b", "bx", "bl", "blx", "bxns", "blxns", "tbb", "tbh"}
ARMV6M_WIDE = {"bl", "mrs", "msr", "dmb", "dsb", "isb"}
# 16-bit instructions that ARMv6-M does not have: cbz and cbnz (ARMv7-M), bxns and blxns
# (Armv8-M Security Extension)
ARMV6M_FORBIDDEN = {"cbz", "cbnz", "bxns", "blxns"}
RV_COND_BRANCH = {"beq", "bne", "blt", "bge", "bltu", "bgeu", "beqz", "bnez", "blez", "bgez", "bltz",
                  "bgtz", "bgt", "ble", "bgtu", "bleu", "c.beqz", "c.bnez"}
# Mnemonic prefixes outside RV32IMC: atomics (A), floating point (F, D, and their compressed
# forms) and the conditional zero instructions (Zicond), in case a Capstone version decodes them.
RV32IMC_FORBIDDEN = ("amo", "lr.", "sc.", "czero.", "c.fl", "c.fs")
X86_COND = {"jrcxz", "jecxz", "loop", "loope", "loopne"}


def _mn(insn):
    m = insn.mnemonic.lower()
    for suffix in (".w", ".n"):
        if m.endswith(suffix):
            m = m[: -len(suffix)]
    return m


def _arm_base(m):
    """The mnemonic without the condition code that an instruction inside an IT block
    carries, so that bicne stays bic and popeq becomes pop."""
    for c in ARM_CONDS:
        if m.endswith(c) and len(m) > len(c):
            return m[: -len(c)]
    return m


def _arm_writes_pc(base, ops):
    """True if the instruction writes the program counter: a branch or call, a load or pop
    whose register list holds pc, or any instruction whose destination is pc."""
    if base in ARM_JUMPS:
        return True
    if base == "pop" or base.startswith("ldm"):
        return "pc" in ops.replace("{", ",").replace("}", ",").split(",")
    return ops.startswith("pc,")


def _int(text):
    text = text.strip().lstrip("#")
    try:
        return int(text, 0)
    except ValueError:
        return None


def is_it(m):
    return m.startswith("it") and m.isalpha() and len(m) <= 5 and set(m[2:]) <= {"t", "e"}


def _undecodable_length(profile, code, offset):
    """Bytes to step over at an instruction that Capstone cannot decode: the length that its
    first halfword gives on RISC-V and in Thumb, one byte on x86-64."""
    if profile.arch == "riscv":
        return 4 if code[offset] & 3 == 3 else 2
    if profile.arch == "arm":
        return 4 if int.from_bytes(code[offset:offset + 2], "little") >> 11 in (0b11101, 0b11110, 0b11111) else 2
    return 1


def disassemble(profile, code, addr, data_ranges=(), resume=False):
    """Disassemble code that starts at addr, skipping data inside the code (Arm literal
    pools), which the $d mapping symbols mark. Capstone stops at an instruction that it
    cannot decode. With `resume` the disassembly steps over it and goes on, otherwise it
    ends there, and the check of the decoded bytes of a function sees the gap."""
    md = capstone.Cs(profile.cs_arch, profile.cs_mode)
    md.detail = False
    end = addr + len(code)
    pieces, cursor = [], addr
    for lo, hi in sorted(data_ranges):
        if hi <= addr or lo >= end:
            continue
        if lo > cursor:
            pieces.append((cursor, lo))
        cursor = max(cursor, hi)
    if cursor < end:
        pieces.append((cursor, end))
    out = []
    for lo, hi in pieces:
        start = lo
        while start < hi:
            got = list(md.disasm(code[start - addr: hi - addr], start))
            out += got
            start = got[-1].address + got[-1].size if got else start
            if not resume or start >= hi:
                break
            start += _undecodable_length(profile, code, start - addr)
    return out


def _classify_arm(insn, m, ops, in_it):
    """Kind and absolute target of one Arm instruction."""
    if in_it:
        base = _arm_base(m)
        if _arm_writes_pc(base, ops):
            target = _int(ops) if base in ("b", "bl") else None
            return "cond_branch", target
        return "predicated", None
    if m in ARM_COND_BRANCH:
        return "cond_branch", _int(ops.split(",")[-1])
    if m in ("bl", "blx", "blxns"):
        # a direct call has an immediate target, any register (r0 to r8, sb, sl, fp, ip, lr)
        # makes it an indirect call, and blxns (Armv8-M) always takes a register
        target = _int(ops)
        return ("call", target) if target is not None else ("indirect", None)
    if m == "b":
        return "jump", _int(ops)
    if m in ("bx", "bxns"):
        return (None, None) if ops == "lr" else ("indirect", None)
    if m in ("tbb", "tbh"):
        return "indirect", None
    if m.startswith("ldm") and "pc" in ops.split("{", 1)[-1].rstrip("}").split(","):
        # a load of the PC from memory, except one that counts up from the stack with
        # writeback, which returns like pop. Capstone prints that form as pop, and the
        # encoding with the PC as its only register as ldm.w sp!, {pc}, which D2 treats
        # like pop as well, although the architecture makes that encoding UNPREDICTABLE
        # (LDM T2 needs two or more registers). ldmdb sp! counts down from the stack and
        # does not return.
        return (None, None) if m.split(".")[0] == "ldm" and ops.startswith("sp!") else ("indirect", None)
    if m.split(".")[0] == "ldr" and ops == "pc,[sp],#4":
        # the encoding of pop.w {pc}, which Capstone prints as this load, returns
        return None, None
    if m != "pop" and not m.startswith("ldm") and ops.startswith("pc,"):
        return "indirect", None
    return None, None


def _classify_riscv(insn, m, ops):
    """Kind and absolute target of one RISC-V instruction. Capstone prints the immediate
    of jal, j, c.j and c.jal as an offset from the instruction."""
    parts = ops.split(",") if ops else []
    if m in RV_COND_BRANCH:
        off = _int(parts[-1]) if parts else None
        return "cond_branch", (insn.address + off) if off is not None else None
    if m in ("jal", "c.jal", "j", "c.j"):
        off = _int(parts[-1]) if parts else None
        target = (insn.address + off) if off is not None else None
        link = parts[0] if (m == "jal" and len(parts) == 2) else ("ra" if m in ("jal", "c.jal") else "zero")
        return ("jump", target) if link == "zero" else ("call", target)
    if m in ("jalr", "c.jalr"):
        return "indirect", None
    if m in ("jr", "c.jr"):
        return (None, None) if ops in ("ra",) else ("indirect", None)
    return None, None


def _classify_x86(insn, m, ops):
    if (m.startswith("j") and m != "jmp") or m in X86_COND:
        return "cond_branch", _int(ops)
    if m == "call":
        return ("call", _int(ops)) if ops.startswith("0x") else ("indirect", None)
    if m == "jmp":
        return ("jump", _int(ops)) if ops.startswith("0x") else ("indirect", None)
    if m.startswith("cmov") or m.startswith("set"):
        return "conditional_select", None
    return None, None


def classify(profile, insns):
    """Return (items, it_blocks). items: one dict per relevant instruction, with its kind
    and, for direct branches, jumps and calls, its absolute target.
    it_blocks maps the address of an IT instruction to the addresses it predicates."""
    items, it_blocks = [], {}
    pending = 0
    current_it = None
    for insn in insns:
        m = _mn(insn)
        ops = insn.op_str.lower().replace(" ", "")
        kind, target = None, None
        if profile.arch == "arm":
            if pending:
                it_blocks[current_it].append(insn.address)
                pending -= 1
                kind, target = _classify_arm(insn, m, ops, in_it=True)
            elif is_it(m):
                kind = "it_block"
                pending = len(m) - 1
                current_it = insn.address
                it_blocks[current_it] = []
            else:
                kind, target = _classify_arm(insn, m, ops, in_it=False)
        elif profile.arch == "riscv":
            kind, target = _classify_riscv(insn, m, ops)
        elif profile.arch == "x86":
            kind, target = _classify_x86(insn, m, ops)
        if kind is not None:
            items.append({"addr": insn.address, "insn": f"{insn.mnemonic} {insn.op_str}".strip(), "kind": kind,
                          "size": insn.size, "target": target})
    if planted("P07"):
        items = [i for i in items if i["kind"] != "cond_branch"]
    if planted("P08"):
        items = []
    return items, it_blocks


def isa_problems(profile, insns):
    """Instructions that the profile does not have. Cortex-M0+ and RV32IMC are checked."""
    if planted("P18"):
        return []
    bad = []
    if profile.name == "m0plus":
        for insn in insns:
            m = _mn(insn)
            if is_it(m):
                bad.append(f"{insn.address:#x} {insn.mnemonic}")
            elif m in ARMV6M_FORBIDDEN:
                bad.append(f"{insn.address:#x} {insn.mnemonic}")
            elif insn.size == 4 and m not in ARMV6M_WIDE:
                bad.append(f"{insn.address:#x} {insn.mnemonic} (32-bit)")
    elif profile.name == "rv32imc":
        for insn in insns:
            # the mnemonic as Capstone gives it: the Arm width suffixes that _mn strips are
            # part of RISC-V names such as lr.w and sc.w
            m = insn.mnemonic.lower()
            if m.startswith(RV32IMC_FORBIDDEN) or (m.startswith("f") and not m.startswith("fence")):
                bad.append(f"{insn.address:#x} {insn.mnemonic}")
    return bad


CANDIDATE_KINDS = ("cond_branch", "indirect", "call")


def analyse_function(profile, image, name):
    """D2 for one function. A jump to an address outside the function is a tail call and
    counts as a call. Every direct transfer to another function (a call, a tail call, or a
    conditional branch or call that leaves the function) is resolved to a symbol name."""
    sym = image.symbols[name]
    insns = disassemble(profile, image.code(sym), sym.addr, image.data_ranges)
    decoded = sum(i.size for i in insns)
    items, _ = classify(profile, insns)
    calls = []
    for it in items:
        tgt = it["target"]
        leaves = tgt is not None and not (sym.addr <= tgt < sym.addr + sym.size)
        if it["kind"] == "jump" and leaves:
            it["kind"] = "call"
            it["tail"] = True
        if it["kind"] == "call" or (it["kind"] == "cond_branch" and leaves):
            # a call without a known target is named by its instruction
            name = image.symbol_at(tgt) if tgt is not None else None
            calls.append(name or (hex(tgt) if tgt is not None else it["insn"]))
    # Capstone stops at an instruction it cannot decode, which would hide everything after
    # it from D2. Every code byte of the function (literal pools excluded) must be decoded.
    end = sym.addr + sym.size
    code_bytes = sym.size - sum(max(0, min(hi, end) - max(lo, sym.addr)) for lo, hi in image.data_ranges)
    problems = isa_problems(profile, insns)
    if decoded != code_bytes and not planted("P21"):
        problems.append(f"D2 decoded {decoded} of {code_bytes} code bytes")
    return {
        "candidates": [i for i in items if i["kind"] in CANDIDATE_KINDS],
        "predicated": [i for i in items if i["kind"] in ("it_block", "predicated")],
        "conditional_selects": [i for i in items if i["kind"] == "conditional_select"],
        "calls": sorted(set(calls)),
        "isa_problems": problems,
        "decoded_bytes": decoded,
        "size": sym.size,
        "instructions": len(insns),
    }


def callee_isa_problems(profile, image, reachable):
    """The instruction set problems, and the code bytes left undecoded, of every function
    that a cell reaches through calls, each prefixed with the name of its function."""
    if planted("P32"):
        return []
    problems = []
    for callee in sorted(reachable):
        problems += [f"{callee}: {p}" for p in analyse_function(profile, image, callee)["isa_problems"]]
    return problems


def reachable_functions(profile, image, name):
    """Every function that `name` can reach through direct calls and tail calls, itself
    excluded. A call whose target D2 cannot resolve to a function is left out, so a
    divergence behind it is never explained by this set."""
    seen, todo = set(), [name]
    while todo:
        f = todo.pop()
        for callee in analyse_function(profile, image, f)["calls"]:
            if callee in image.symbols and image.symbols[callee].kind == "STT_FUNC" and callee not in seen:
                seen.add(callee)
                todo.append(callee)
    seen.discard(name)
    return seen


def whole_text(profile, image):
    """Classification of the whole .text, used to explain divergences and to normalise traces.
    An instruction that Capstone cannot decode does not hide the code after it."""
    insns = disassemble(profile, image.text_bytes, image.text_start, image.data_ranges, resume=True)
    items, it_blocks = classify(profile, insns)
    kinds = {i["addr"]: i["kind"] for i in items}
    return kinds, it_blocks
