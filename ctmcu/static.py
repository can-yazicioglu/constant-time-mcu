"""D2, the static detector. Disassembles with Capstone and lists every instruction that can
make control flow depend on data: conditional branches, IT blocks and the instructions
they predicate (Arm), indirect jumps and calls. It also checks that a Cortex-M0+ cell uses
only ARMv6-M instructions, because the emulator does not enforce that.
"""
import capstone

from .plant import planted

ARM_COND_BRANCH = {"b" + c for c in ("eq", "ne", "cs", "hs", "cc", "lo", "mi", "pl", "vs", "vc",
                                      "hi", "ls", "ge", "lt", "gt", "le")} | {"cbz", "cbnz"}
ARMV6M_WIDE = {"bl", "mrs", "msr", "dmb", "dsb", "isb"}
ARMV6M_FORBIDDEN = {"cbz", "cbnz"}
RV_COND_BRANCH = {"beq", "bne", "blt", "bge", "bltu", "bgeu", "beqz", "bnez", "blez", "bgez", "bltz",
                  "bgtz", "bgt", "ble", "bgtu", "bleu", "c.beqz", "c.bnez"}
X86_COND = {"jrcxz", "jecxz", "loop", "loope", "loopne"}


def _mn(insn):
    m = insn.mnemonic.lower()
    for suffix in (".w", ".n"):
        if m.endswith(suffix):
            m = m[: -len(suffix)]
    return m


def disassemble(profile, code, addr, data_ranges=()):
    """Disassemble code that starts at addr, skipping data inside the code (Arm literal
    pools), which the $d mapping symbols mark."""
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
        out += list(md.disasm(code[lo - addr: hi - addr], lo))
    return out


def classify(profile, insns):
    """Return (items, it_blocks). items: one dict per relevant instruction.
    it_blocks maps the address of an IT instruction to the addresses it predicates."""
    items, it_blocks = [], {}
    pending = 0
    current_it = None
    for idx, insn in enumerate(insns):
        m = _mn(insn)
        ops = insn.op_str.lower().replace(" ", "")
        kind = None
        if profile.arch == "arm":
            if pending:
                it_blocks[current_it].append(insn.address)
                pending -= 1
                kind = "cond_branch" if (m.startswith("b") and m not in ("bl", "blx", "bic", "bics", "bfi", "bfc", "bkpt")) else "predicated"
            elif m.startswith("it") and m.isalpha() and len(m) <= 5 and set(m[2:]) <= {"t", "e"}:
                kind = "it_block"
                pending = len(m) - 1
                current_it = insn.address
                it_blocks[current_it] = []
            elif m in ARM_COND_BRANCH:
                kind = "cond_branch"
            elif m in ("bl", "blx"):
                kind = "call" if not ops.startswith("r") else "indirect"
            elif m == "bx":
                kind = None if ops == "lr" else "indirect"
            elif m in ("tbb", "tbh"):
                kind = "indirect"
            elif (m == "mov" and ops.startswith("pc,")) or (m == "ldr" and ops.startswith("pc,")):
                kind = "indirect"
        elif profile.arch == "riscv":
            if m in RV_COND_BRANCH:
                kind = "cond_branch"
            elif m in ("jal", "c.jal", "call"):
                kind = "call" if (m != "jal" or ops.startswith("ra,") or "," not in ops) else None
                if m == "jal" and ops.startswith("zero,"):
                    kind = None
            elif m in ("jalr", "c.jalr"):
                kind = "indirect"
            elif m in ("jr", "c.jr"):
                kind = None if ops in ("ra",) else "indirect"
            elif m == "ret":
                kind = None
        elif profile.arch == "x86":
            if (m.startswith("j") and m != "jmp") or m in X86_COND:
                kind = "cond_branch"
            elif m == "call":
                kind = "call" if ops.startswith("0x") else "indirect"
            elif m == "jmp":
                kind = None if ops.startswith("0x") else "indirect"
            elif m.startswith("cmov") or m.startswith("set"):
                kind = "conditional_select"
        if kind is not None:
            items.append({"addr": insn.address, "insn": f"{insn.mnemonic} {insn.op_str}".strip(), "kind": kind,
                          "size": insn.size})
    if planted("P07"):
        items = [i for i in items if i["kind"] != "cond_branch"]
    if planted("P08"):
        items = []
    return items, it_blocks


def isa_problems(profile, insns):
    """Instructions that the profile does not have. Only Cortex-M0+ is checked."""
    if profile.name != "m0plus":
        return []
    bad = []
    for insn in insns:
        m = _mn(insn)
        if m.startswith("it") and m.isalpha() and set(m[2:]) <= {"t", "e"} and len(m) <= 5:
            bad.append(f"{insn.address:#x} {insn.mnemonic}")
        elif m in ARMV6M_FORBIDDEN:
            bad.append(f"{insn.address:#x} {insn.mnemonic}")
        elif insn.size == 4 and m not in ARMV6M_WIDE:
            bad.append(f"{insn.address:#x} {insn.mnemonic} (32-bit)")
    return bad


CANDIDATE_KINDS = ("cond_branch", "indirect", "call")


def analyse_function(profile, image, name):
    sym = image.symbols[name]
    insns = disassemble(profile, image.code(sym), sym.addr, image.data_ranges)
    decoded = sum(i.size for i in insns)
    items, _ = classify(profile, insns)
    calls = []
    for it in items:
        if it["kind"] == "call":
            target = it["insn"].split()[-1]
            try:
                tgt = int(target, 16)
                calls.append(image.symbol_at(tgt) or hex(tgt))
            except ValueError:
                calls.append(target)
    return {
        "candidates": [i for i in items if i["kind"] in CANDIDATE_KINDS],
        "predicated": [i for i in items if i["kind"] in ("it_block", "predicated")],
        "conditional_selects": [i for i in items if i["kind"] == "conditional_select"],
        "calls": calls,
        "isa_problems": isa_problems(profile, insns),
        "decoded_bytes": decoded,
        "size": sym.size,
        "instructions": len(insns),
    }


def whole_text(profile, image):
    """Classification of the whole .text, used to explain divergences and to normalise traces."""
    insns = disassemble(profile, image.text_bytes, image.text_start, image.data_ranges)
    items, it_blocks = classify(profile, insns)
    kinds = {i["addr"]: i["kind"] for i in items}
    return kinds, it_blocks
