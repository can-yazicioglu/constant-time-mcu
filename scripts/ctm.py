#!/usr/bin/env python3
"""Command-line entry point. Puts the repository on the import path and dispatches.

Usage:
  .venv/bin/python -I scripts/ctm.py selftest [CHECK ...]
  .venv/bin/python -I scripts/ctm.py matrix rq2|rq1|rq3 [--budget SECONDS] [--out FILE]
  .venv/bin/python -I scripts/ctm.py compare rq2|rq1|rq3 FILE_A FILE_B
  .venv/bin/python -I scripts/ctm.py disasm FUNCTION PROFILE COMPILER LEVEL [VARIANT] [--code CODE] [--extra FLAG ...]

rq2 results go to results/cells.jsonl, rq3 results to results/protections.jsonl. rq1 results go to private/cases.jsonl first and
are copied to results/ only if no cell is missing and every cell of the post-fix library code is clean in D1 and not flagged by D3.
With --out, rq1 results stay in the given file and nothing is copied.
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
    if command == "disasm":
        from ctmcu import cell, disasm
        from ctmcu.build import ASSEMBLER
        # --code names the Kyber commit of the case function (kyber-b628ba7 or kyber-9b8d306),
        # --extra adds one compiler option that cells of the matrices use, and can be repeated
        usage = "usage: disasm FUNCTION PROFILE COMPILER LEVEL [VARIANT] [--code CODE] [--extra FLAG ...]"
        args, code, extra = [], None, []
        while rest:
            item = rest.pop(0)
            if item in ("--code", "--extra"):
                if not rest:
                    print(usage)
                    return 2
                if item == "--code":
                    code = rest.pop(0)
                else:
                    extra.append(rest.pop(0))
            else:
                args.append(item)
        if len(args) not in (4, 5):
            print(usage)
            return 2
        problem = disasm.unknown_names(args, code) or disasm.unused_options(args[0], code, extra)
        if problem:
            print(f"{problem}\n{usage}")
            return 2
        if cell.BY_NAME[args[0]].tier == "control":
            # a control is assembled by one fixed compiler at no optimisation level
            print(f"note: {args[0]} is assembled by {ASSEMBLER}, so COMPILER and LEVEL do not change it",
                  file=sys.stderr)
        problem = disasm.unknown_extra(extra)
        if problem:
            print(f"{problem}\n{usage}")
            return 2
        spec = {"function": args[0], "profile": args[1], "compiler": args[2], "level": args[3],
                "variant": args[4] if len(args) == 5 else "plain", "extra": extra}
        if code:
            spec["code"] = code
        elif disasm.needs_code(args[0]):
            print("this function is built from the Kyber sources: add --code kyber-b628ba7 or --code kyber-9b8d306")
            return 2
        from ctmcu.build import BuildError
        try:
            lines = disasm.listing(spec)
        except (BuildError, RuntimeError) as exc:
            # for example a control that is written for other profiles, or an extra option
            # that changes the cell: the message with the compiler's own lines, at most 20
            print("cannot show this cell: " + "\n".join(str(exc).strip().splitlines()[:20]))
            return 2
        except FileNotFoundError as exc:
            # a compiler or a library source that make setup has not fetched
            print(f"cannot show this cell: {exc.filename} is missing, run make setup first")
            return 2
        print("\n".join(lines))
        return 0
    if command in ("matrix", "compare"):
        from ctmcu import matrix
        if not rest or rest[0] not in matrix.LOGS:
            print("known sets: " + ", ".join(matrix.LOGS))
            return 2
        if command == "compare":
            if len(rest) != 3:
                print("usage: compare rq2|rq1|rq3 FILE_A FILE_B")
                return 2
            return matrix.compare_set(rest[0], rest[1], rest[2])
        options, extra = {}, rest[1:]
        while extra:
            item = extra.pop(0)
            if item not in ("--budget", "--out") or not extra:
                print("usage: matrix rq2|rq1|rq3 [--budget SECONDS] [--out FILE]")
                return 2
            options[item] = extra.pop(0)
        try:
            budget = float(options.get("--budget", 480))
        except ValueError:
            print(f"--budget needs a number of seconds, not {options['--budget']}")
            return 2
        # the log, the release of RQ1 and the exit status are matrix.run_set's, which the
        # unit tests run
        return matrix.run_set(rest[0], out=options.get("--out"), budget_s=budget)
    print(f"unknown command {command}")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
