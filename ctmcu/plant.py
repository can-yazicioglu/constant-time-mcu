"""Planted faults. Each one breaks the harness on purpose so that a gate can show that
the checks catch it. They are switched on only through the environment variable
CTMCU_PLANT, never in a normal run.
"""
import os

FAULTS = {
    "P01": "D1 feeds the same secret to every run",
    "P02": "D1 records only the first executed instruction",
    "P03": "the output check uses a wrong reference (operands swapped)",
    "P04": "emulation starts two bytes after the function entry",
    "P05": "arguments are written into the argument registers in reverse order",
    "P06": "on Arm the Thumb bit is dropped from the start address",
    "P07": "D2 ignores conditional branches",
    "P08": "D2 reports no candidate at all",
    "P09": "the build replaces the optimisation level by -O0",
    "P10": "the input generator varies the public parameters too",
    "P11": "the output check is skipped",
    "P12": "the input seed depends on the clock",
    "P13": "D2 ignores the Arm mapping symbols and decodes literal pools as code",
    "P14": "the recompute script counts one violation too many (scripts/recompute.py)",
    "P15": "the recompute script misreads the first RQ1 expectation (scripts/recompute_more.py)",
    "P16": "the recompute script counts one RQ3 violation too many (scripts/recompute_more.py)",
    "P17": "D3 does not mark the secret as undefined for Memcheck",
    "P18": "D2 does not check the instruction set of the Cortex-M0+ and RV32IMC profiles",
    "P19": "the build does not read the GlobalISel fallback reports",
    "P20": "the build drops -mno-unaligned-access on the Arm profiles",
    "P21": "D2 does not check that every code byte of the function was decoded",
    "P22": "D3 ignores a Memcheck error of another kind",
    "P23": "D3 ignores the exit status and a fatal signal when the cell has a report",
    "P24": "a cell stays valid when the native run under Memcheck gives wrong outputs",
    "P25": "D3 runs Valgrind with the caller's environment and does not check its options",
    "P26": "D3 does not check the options that Valgrind ran with",
    "P27": "a cell stays valid when D3 ends in an error",
    "P28": "D3 ignores an exit status that does not match the errors",
    "P29": "a GlobalISel fallback in a function that the cell reaches through calls leaves the cell valid",
    "P30": "the compilers, the linker, the disassembler and the version checks of ctmcu run with the caller's environment",
    "P31": "D3 does not check the version that Valgrind reports",
    "P32": "D2 does not check the instruction set of the functions that a cell reaches through calls",
    "P33": "D3 does not count the wrong outputs of a run in which Memcheck reported",
    "P34": "D1 compares the input buffers with their contents after the run",
}


def planted(fault_id):
    return os.environ.get("CTMCU_PLANT", "") == fault_id
