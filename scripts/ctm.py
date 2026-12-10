#!/usr/bin/env python3
"""Command-line entry point. Puts the repository on the import path and dispatches.

Usage:
  python3 -I scripts/ctm.py selftest [CHECK ...]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    command, rest = argv[0], argv[1:]
    if command == "selftest":
        from ctmcu import selftest
        return selftest.main(rest)
    print(f"unknown command {command}")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
