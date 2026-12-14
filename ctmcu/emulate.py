"""D1, the dynamic detector. Runs one function in Unicorn under the profile's calling
convention and records the sequence of executed instruction addresses.

Unicorn does not call the code hook for an instruction inside an Arm IT block whose
condition fails. On hardware that instruction is fetched and behaves as a no-op, so the
address sequence does not change. normalise() therefore puts every instruction of an IT
block into the trace. A branch that ends an IT block still changes the addresses that
follow, so it is still seen.
"""
import struct

import unicorn
from unicorn import UcError

from .plant import planted
from .profiles import (BUF_BASE, BUF_SIZE, RET_ADDR, STACK_BASE, STACK_SIZE, STACK_TOP)

PAGE = 0x1000
MAX_INSNS = 5_000_000

ELEM = {"u8": ("<B", 1), "u16": ("<H", 2), "i16": ("<h", 2), "u32": ("<I", 4), "i32": ("<i", 4),
        "u64": ("<Q", 8)}


class EmulationError(Exception):
    pass


def _align_down(x):
    return x & ~(PAGE - 1)


def _align_up(x):
    return (x + PAGE - 1) & ~(PAGE - 1)


def pack(elem, values):
    fmt, _ = ELEM[elem]
    return b"".join(struct.pack(fmt, v) for v in values)


def unpack(elem, data, count):
    fmt, size = ELEM[elem]
    return [struct.unpack(fmt, data[i * size:(i + 1) * size])[0] for i in range(count)]


def normalise(raw, it_blocks):
    if not it_blocks:
        return list(raw)
    out = []
    i = 0
    n = len(raw)
    while i < n:
        a = raw[i]
        out.append(a)
        i += 1
        block = it_blocks.get(a)
        if block:
            members = set(block)
            while i < n and raw[i] in members:
                i += 1
            out.extend(block)
    return out


def run(profile, image, entry, args, buffers, it_blocks, collect_trace=True):
    """Call the function once.

    args: list of ("scalar", value) or ("buffer", name), in argument order.
    buffers: name to dict(elem=..., count=..., data=[...]) for every buffer argument.
    Returns (return value as unsigned 32-bit, {name: values after the call}, trace).
    """
    uc = unicorn.Uc(profile.uc_arch, profile.uc_mode)
    if profile.uc_cpu is not None:
        uc.ctl_set_cpu_model(profile.uc_cpu)

    ranges = [(_align_down(RET_ADDR), _align_down(RET_ADDR) + PAGE)]
    for vaddr, data, memsz in image.segments:
        ranges.append((_align_down(vaddr), _align_up(vaddr + max(memsz, len(data)))))
    ranges.sort()
    merged = []
    for lo, hi in ranges:
        if merged and lo <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    for lo, hi in merged:
        uc.mem_map(lo, hi - lo)
    # D1 runs only on the core model that the profile names (in its M-class mode Unicorn 2.1.4
    # builds its Cortex-M33 model whatever Cortex-M model is asked for)
    if profile.uc_cpu is not None and uc.ctl_get_cpu_model() != profile.uc_cpu:
        raise EmulationError(f"Unicorn built the CPU model {uc.ctl_get_cpu_model()}, not {profile.uc_cpu}")
    for vaddr, data, memsz in image.segments:
        uc.mem_write(vaddr, data + b"\0" * (memsz - len(data)))
    uc.mem_map(BUF_BASE, BUF_SIZE)
    uc.mem_map(STACK_BASE, STACK_SIZE)

    addr_of = {}
    cursor = BUF_BASE
    for name, spec in buffers.items():
        blob = pack(spec["elem"], spec["data"])
        uc.mem_write(cursor, blob)
        addr_of[name] = cursor
        cursor += (len(blob) + 63) & ~63

    values = [v if kind == "scalar" else addr_of[v] for kind, v in args]
    if planted("P05"):
        values = list(reversed(values))
    if len(values) > len(profile.arg_regs):
        raise EmulationError("too many arguments for register passing")
    for reg, v in zip(profile.arg_regs, values):
        if profile.bits == 64 and profile.arch == "riscv":
            v = v & 0xFFFFFFFF
            v = v - (1 << 32) if v & 0x80000000 else v       # sign-extend 32-bit values, RISC-V LP64 rule
            v &= (1 << 64) - 1
        uc.reg_write(reg, v)

    sp = STACK_TOP
    if profile.link_reg is None:
        sp -= 8
        uc.mem_write(sp, struct.pack("<Q", RET_ADDR))
    else:
        uc.reg_write(profile.link_reg, RET_ADDR | (1 if profile.thumb else 0))
    uc.reg_write(profile.sp_reg, sp)

    trace = []
    events = []

    if collect_trace:
        if planted("P02"):
            def hook_code(u, address, size, user):
                if not trace:
                    trace.append(address)
        else:
            def hook_code(u, address, size, user):
                trace.append(address)
        uc.hook_add(unicorn.UC_HOOK_CODE, hook_code)

    def hook_intr(u, intno, user):
        events.append(f"exception {intno}")
        u.emu_stop()

    uc.hook_add(unicorn.UC_HOOK_INTR, hook_intr)

    start = entry
    if planted("P04"):
        start += 2
    if profile.thumb and not planted("P06"):
        start |= 1
    try:
        uc.emu_start(start, RET_ADDR, count=MAX_INSNS)
    except UcError as exc:
        raise EmulationError(f"{exc} at pc={uc.reg_read(profile.pc_reg):#x}") from exc
    pc = uc.reg_read(profile.pc_reg)
    if events or pc != RET_ADDR:
        raise EmulationError(f"did not return: pc={pc:#x}, events={events}, steps={len(trace)}")

    ret = uc.reg_read(profile.ret_reg) & 0xFFFFFFFF
    out = {}
    for name, spec in buffers.items():
        size = ELEM[spec["elem"]][1] * spec["count"]
        out[name] = unpack(spec["elem"], bytes(uc.mem_read(addr_of[name], size)), spec["count"])
    return ret, out, normalise(trace, it_blocks)


def first_divergence(t1, t2):
    """Index of the first position where the traces differ, or None if they are equal."""
    n = min(len(t1), len(t2))
    for i in range(n):
        if t1[i] != t2[i]:
            return i
    if len(t1) != len(t2):
        return n
    return None
