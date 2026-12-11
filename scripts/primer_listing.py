#!/usr/bin/env python3
"""Write the disassembly listings that docs/primer.md walks through.

Builds corpus/tierA/a01_sel_and_or.c with the same flags as a matrix cell and prints
the function with llvm-objdump. Needs the pinned toolchains (scripts/fetch_toolchains.py).

Usage:
  .venv/bin/python -I scripts/primer_listing.py            write docs/primer-listings.txt (make listings)
  .venv/bin/python -I scripts/primer_listing.py --check    fail if the committed file differs
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ctmcu import disasm  # noqa: E402

OUT = ROOT / "docs" / "primer-listings.txt"
FUNCTION = "ct_sel_and_or"
CASES = (("m0plus", "llvm-23.1.7", "-O2"), ("m4", "llvm-23.1.7", "-O2"), ("rv32imc", "llvm-23.1.7", "-O2"))


def listing():
    parts = [f"Disassembly of {FUNCTION} (corpus/tierA/a01_sel_and_or.c), plain variant, as linked for a matrix cell.",
             f"Built by scripts/primer_listing.py and shown with {Path(disasm.OBJDUMP).name} 18.",
             ""]
    for profile, compiler, level in CASES:
        spec = {"function": FUNCTION, "profile": profile, "compiler": compiler, "level": level, "variant": "plain",
                "extra": []}
        parts += [f"== {profile}, {compiler}, {level}", *disasm.listing(spec), ""]
    return "\n".join(parts)


def main(argv):
    text = listing()
    if "--check" in argv:
        same = OUT.exists() and OUT.read_text() == text
        print(f"primer listing: {'PASS' if same else 'FAIL, docs/primer-listings.txt differs'}")
        return 0 if same else 1
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
