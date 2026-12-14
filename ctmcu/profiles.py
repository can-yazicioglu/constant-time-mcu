"""Target profiles: compiler target and flags, emulator and disassembler set-up, ABI."""
from dataclasses import dataclass, field

import capstone
import unicorn
from unicorn import arm_const as A
from unicorn import riscv_const as R
from unicorn import x86_const as X

# Fixed memory layout, identical for every profile.
RET_ADDR = 0x0000F000      # the function returns here, which ends the emulation
CODE_BASE = 0x00010000     # .text and .rodata (linker script)
DATA_BASE = 0x20000000     # .data and .bss (linker script)
BUF_BASE = 0x20040000      # buffers written by the harness
BUF_SIZE = 0x00040000
STACK_BASE = 0x20080000
STACK_SIZE = 0x00040000
STACK_TOP = STACK_BASE + STACK_SIZE - 0x40


@dataclass(frozen=True)
class Profile:
    name: str
    arch: str                 # arm, riscv or x86
    bits: int                 # register width
    triple: str
    cpu_flags: tuple
    uc_arch: int
    uc_mode: int
    uc_cpu: int | None
    cs_arch: int
    cs_mode: int
    arg_regs: tuple
    ret_reg: int
    sp_reg: int
    link_reg: int | None      # None means the return address goes on the stack
    pc_reg: int
    thumb: bool = False
    asm_source: str = ""      # controls source for this architecture
    extra_flags: tuple = field(default_factory=tuple)
    # Target features that the real cc1 line must enable ("+name"), and those it may
    # enable in addition because a compiler version lists implied extensions. Any other
    # enabled feature makes the cell invalid (toolchains.check_real_flags).
    features: tuple = field(default_factory=tuple)
    features_optional: tuple = field(default_factory=tuple)


# The Arm profiles leave out the M-class mode of Unicorn (UC_MODE_MCLASS). In that mode
# Unicorn 2.1.4 builds its Cortex-M33 model whatever Cortex-M model is asked for. Without it, it
# builds the model asked for, an M-profile core, and emulate.run checks the model it built.
PROFILES = {
    "m0plus": Profile(
        "m0plus", "arm", 32, "thumbv6m-none-eabi", ("-mcpu=cortex-m0plus", "-mfloat-abi=soft"),
        unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB, A.UC_CPU_ARM_CORTEX_M0,
        capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB | capstone.CS_MODE_MCLASS,
        (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3), A.UC_ARM_REG_R0,
        A.UC_ARM_REG_SP, A.UC_ARM_REG_LR, A.UC_ARM_REG_PC, thumb=True, asm_source="controls/arm_thumb.S",
        extra_flags=("-mno-unaligned-access",), features=("soft-float", "soft-float-abi", "strict-align")),
    "m4": Profile(
        "m4", "arm", 32, "thumbv7em-none-eabi", ("-mcpu=cortex-m4", "-mfloat-abi=soft"),
        unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB, A.UC_CPU_ARM_CORTEX_M4,
        capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB | capstone.CS_MODE_MCLASS,
        (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3), A.UC_ARM_REG_R0,
        A.UC_ARM_REG_SP, A.UC_ARM_REG_LR, A.UC_ARM_REG_PC, thumb=True, asm_source="controls/arm_thumb.S",
        extra_flags=("-mno-unaligned-access",), features=("soft-float", "soft-float-abi", "dsp", "hwdiv", "strict-align")),
    "m33": Profile(
        "m33", "arm", 32, "thumbv8m.main-none-eabi", ("-mcpu=cortex-m33", "-mfloat-abi=soft"),
        unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB, A.UC_CPU_ARM_CORTEX_M33,
        capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB | capstone.CS_MODE_MCLASS | capstone.CS_MODE_V8,
        (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3), A.UC_ARM_REG_R0,
        A.UC_ARM_REG_SP, A.UC_ARM_REG_LR, A.UC_ARM_REG_PC, thumb=True, asm_source="controls/arm_thumb.S",
        extra_flags=("-mno-unaligned-access",), features=("soft-float", "soft-float-abi", "dsp", "hwdiv", "strict-align")),
    "rv32imc": Profile(
        "rv32imc", "riscv", 32, "riscv32-unknown-elf", ("-march=rv32imc", "-mabi=ilp32"),
        unicorn.UC_ARCH_RISCV, unicorn.UC_MODE_RISCV32, R.UC_CPU_RISCV32_ANY,
        capstone.CS_ARCH_RISCV, capstone.CS_MODE_RISCV32 | capstone.CS_MODE_RISCVC,
        (R.UC_RISCV_REG_A0, R.UC_RISCV_REG_A1, R.UC_RISCV_REG_A2, R.UC_RISCV_REG_A3), R.UC_RISCV_REG_A0,
        R.UC_RISCV_REG_SP, R.UC_RISCV_REG_RA, R.UC_RISCV_REG_PC, asm_source="controls/riscv.S",
        extra_flags=("-msmall-data-limit=0",), features=("m", "c", "relax"),
        features_optional=("i", "zmmul", "zca")),
    "rv64": Profile(
        "rv64", "riscv", 64, "riscv64-unknown-elf", ("-march=rv64imac", "-mabi=lp64"),
        unicorn.UC_ARCH_RISCV, unicorn.UC_MODE_RISCV64, R.UC_CPU_RISCV64_ANY,
        capstone.CS_ARCH_RISCV, capstone.CS_MODE_RISCV64 | capstone.CS_MODE_RISCVC,
        (R.UC_RISCV_REG_A0, R.UC_RISCV_REG_A1, R.UC_RISCV_REG_A2, R.UC_RISCV_REG_A3), R.UC_RISCV_REG_A0,
        R.UC_RISCV_REG_SP, R.UC_RISCV_REG_RA, R.UC_RISCV_REG_PC, asm_source="controls/riscv.S",
        extra_flags=("-msmall-data-limit=0",), features=("m", "a", "c", "relax"),
        features_optional=("i", "zmmul", "zaamo", "zalrsc", "zca")),
    "x86_64": Profile(
        "x86_64", "x86", 64, "x86_64-unknown-linux-gnu", (),
        unicorn.UC_ARCH_X86, unicorn.UC_MODE_64, None,
        capstone.CS_ARCH_X86, capstone.CS_MODE_64,
        (X.UC_X86_REG_RDI, X.UC_X86_REG_RSI, X.UC_X86_REG_RDX, X.UC_X86_REG_RCX), X.UC_X86_REG_RAX,
        X.UC_X86_REG_RSP, None, X.UC_X86_REG_RIP, asm_source="controls/x86_64.S",
        extra_flags=("-fcf-protection=none",)),
}

MATRIX_PROFILES = ("m0plus", "m4", "m33", "rv32imc")
BRIDGE_PROFILES = ("x86_64", "rv64")
