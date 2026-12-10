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
}


def planted(fault_id):
    return os.environ.get("CTMCU_PLANT", "") == fault_id
