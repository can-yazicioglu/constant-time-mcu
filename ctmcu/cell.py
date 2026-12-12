"""One cell of the matrix: build, run D1 over all inputs with the output check, run D2,
check that D1 and D2 agree, and return one JSON-ready record.
"""
import hashlib
import json
import tempfile
from pathlib import Path

from . import HARNESS_VERSION, build, emulate, inputs, static, toolchains
from .functions import BY_NAME
from .plant import planted
from .profiles import PROFILES

ROOT = Path(__file__).resolve().parent.parent
CORPUS_INCLUDE = ROOT / "corpus"
RUNTIME_INCLUDE = ROOT / "runtime" / "include"
KYBER_FILES = ("poly.c", "ntt.c", "reduce.c", "cbd.c", "fips202.c", "symmetric-shake.c", "verify.c")
VARIANT_DEFINES = {"plain": [], "asm_barrier": ["CTM_VARIANT_ASM"], "asm_volatile_barrier": ["CTM_VARIANT_ASM_VOLATILE"],
                   "volatile_barrier": ["CTM_VARIANT_VOLATILE"], "flags_gm": [], "flags_gm_ctgrep": []}
# Flag sets from the papers, spelled as there (docs/background.md, S3 Section V and S4 Section 7.3).
# The x86 cmov option controls an x86-only pass, so it is passed on x86-64 only.
GM_X86 = ("-mllvm --x86-cmov-converter=false",)
GM_FLAGS = ("-mllvm --disable-cgp-select2branch=true", "-mllvm --unswitch-threshold=1", "-fno-vectorize")
CTGREP_FLAGS = ("-mllvm --disable-select-optimize=true", "-mllvm --fast-isel=false")


def variant_flags(variant, profile):
    """The compiler flags that a variant adds, for one profile."""
    if variant not in ("flags_gm", "flags_gm_ctgrep"):
        return ()
    flags = (GM_X86 if profile.arch == "x86" else ()) + GM_FLAGS
    return flags + (CTGREP_FLAGS if variant == "flags_gm_ctgrep" else ())


def cell_id(spec):
    key = json.dumps(spec, sort_keys=True)
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def _args_and_buffers(function, values):
    args, buffers = [], {}
    for p in function.params:
        if p.kind == "buf":
            data = values[p.name]
            if p.direction == "out":
                data = [0] * p.count
            buffers[p.name] = {"elem": p.elem, "count": p.count, "data": list(data)}
            args.append(("buffer", p.name))
        else:
            args.append(("scalar", values[p.name] & 0xFFFFFFFF))
    return args, buffers


def _expected(function, values):
    v = dict(values)
    if planted("P03"):
        names = [p.name for p in function.params if p.kind != "buf"]
        if len(names) >= 2:
            v[names[-1]], v[names[-2]] = v[names[-2]], v[names[-1]]
    return function.reference(v)


def _compare(function, ref, ret, outs, values):
    """Compare one run with the reference: the return value, every output buffer, and
    every input buffer, which the function must leave unchanged."""
    problems = []
    if function.returns != "void" and (ref["ret"] & 0xFFFFFFFF) != ret:
        problems.append(f"return {ret:#x} != {ref['ret'] & 0xFFFFFFFF:#x}")
    for p in function.params:
        if p.kind == "buf" and p.direction in ("out", "inout"):
            if list(ref[p.name]) != list(outs[p.name]):
                problems.append(f"buffer {p.name} differs")
        elif p.kind == "buf" and p.direction == "in":
            if list(values[p.name]) != list(outs[p.name]):
                problems.append(f"input buffer {p.name} changed")
    return problems


def build_cell(spec, workdir):
    """Compile or assemble and link. Returns (image, build record). The objects stay in
    `workdir`."""
    prof = PROFILES[spec["profile"]]
    fn = BY_NAME[spec["function"]]
    work = Path(workdir)
    record = {}
    # only the Tier A functions are built in variants: the controls and the case would
    # silently be built plain
    if fn.tier != "A" and spec.get("variant", "plain") != "plain":
        raise ValueError(f"{fn.name} is built without variants, not as {spec['variant']}")
    if fn.tier == "control":
        src = ROOT / (fn.source if fn.source != "@asm" else prof.asm_source)
        obj = work / f"{fn.name}-{prof.name}.o"
        record["object_sha256"] = build.assemble(prof, src, obj)
        record["compiler"] = build.ASSEMBLER
        objects = [obj]
    elif fn.tier == "A":
        obj = work / f"{fn.name}-{prof.name}-{spec['compiler']}-{spec['level']}-{spec['variant']}.o"
        rec = build.compile_c(spec["compiler"], prof, spec["level"], ROOT / fn.source, obj,
                              extra=variant_flags(spec["variant"], prof) + tuple(spec.get("extra", ())),
                              includes=(CORPUS_INCLUDE,),
                              defines=VARIANT_DEFINES[spec["variant"]])
        record.update(rec)
        objects = [obj]
    elif fn.tier == "case":
        src_dir = ROOT / "third_party" / "sources" / spec["code"] / "ref"
        objects, recs = [], []
        tag = f"{spec['code']}-{prof.name}-{spec['compiler']}-{spec['level']}-{len(spec.get('extra', []))}"
        for name in KYBER_FILES:
            obj = work / f"{Path(name).stem}-{tag}.o"
            recs.append(build.compile_c(spec["compiler"], prof, spec["level"], src_dir / name, obj,
                                        extra=tuple(spec.get("extra", ())), includes=(src_dir, RUNTIME_INCLUDE),
                                        defines=("KYBER_K=2",), warnings=False))
            objects.append(obj)
        record.update(recs[0])
        record["cc1_checked"] = all(r["cc1_checked"] for r in recs)
        record["cc1_problems"] = sorted({p for r in recs for p in r["cc1_problems"]})
        record["objects_sha256"] = [r["object_sha256"] for r in recs]
        # Other functions of these files may fall back to SelectionDAG. Only the function
        # under test and the functions it reaches through calls matter (see evaluate): if
        # one of them fell back, its code did not come from GlobalISel.
        record["globalisel_fallback_functions"] = sorted({f for r in recs for f in r["globalisel_fallback_functions"]})
    else:
        raise ValueError(f"unknown tier for {fn.name}")
    record["globalisel_fallback"] = fn.name in record.get("globalisel_fallback_functions", [])
    record["_objects"] = [str(o) for o in objects]
    elf = work / (objects[0].stem + ".elf")
    build.link(prof, objects, elf, fn.name, work)
    record["runtime_sha256"] = build.runtime_sha256(prof, work)
    image = build.read_image(elf, prof)
    record["code_size_object"] = build.object_function_size(objects[0], fn.name, prof)
    return image, record


def evaluate(spec, image, record, objects_note=None):
    """Run D1 (with the output check) and D2 on a built image and complete the record."""
    prof = PROFILES[spec["profile"]]
    fn = BY_NAME[spec["function"]]
    sym = image.symbols[fn.name]
    kinds, it_blocks = static.whole_text(prof, image)
    d2 = static.analyse_function(prof, image, fn.name)

    runs = inputs.generate(fn)
    traces, mismatches, errors = [], [], []
    checked = 0
    for i, values in enumerate(runs):
        use = runs[0] if planted("P01") else values
        args, buffers = _args_and_buffers(fn, use)
        try:
            ret, outs, trace = emulate.run(prof, image, sym.addr, args, buffers, it_blocks)
        except emulate.EmulationError as exc:
            errors.append(f"run {i}: {exc}")
            continue
        traces.append(trace)
        if not planted("P11"):
            # the input buffers are compared with the values that went in (P34: with the
            # buffers after the run, which hides a write to an input buffer)
            problems = _compare(fn, _expected(fn, use), ret, outs, dict(use, **outs) if planted("P34") else use)
            checked += 1
            if problems:
                mismatches.append(f"run {i}: {'; '.join(problems)}")

    verdict, divergence = "error", None
    if traces and not errors:
        verdict = "clean"
        for j in range(1, len(traces)):
            k = emulate.first_divergence(traces[0], traces[j])
            if k is not None:
                verdict = "violation"
                at = traces[0][k - 1] if k > 0 else None
                divergence = {
                    "run_pair": [0, j],
                    "index": k,
                    "branch_addr": at,
                    "branch_symbol": image.symbol_at(at) if at is not None else None,
                    "next_addrs": [traces[0][k] if k < len(traces[0]) else None,
                                   traces[j][k] if k < len(traces[j]) else None],
                }
                break

    reachable = static.reachable_functions(prof, image, fn.name)
    consistency = _consistency(sym, d2, kinds, reachable, verdict, divergence)
    lengths = [len(t) for t in traces]
    executed = set()
    for t in traces:
        executed.update(t)
    record.update({
        "d1": verdict,
        "d1_divergence": divergence,
        "d1_runs": len(runs),
        "d1_errors": errors[:5],
        "outputs_checked": checked,
        "output_mismatches": mismatches[:5],
        "insns_min": min(lengths) if lengths else None,
        "insns_max": max(lengths) if lengths else None,
        "d2_candidates": [f"{c['addr']:#x} {c['insn']} [{c['kind']}]" for c in d2["candidates"]],
        "d2_not_executed": [f"{c['addr']:#x} {c['insn']} [{c['kind']}]" for c in d2["candidates"]
                            if c["addr"] not in executed],
        "d2_predicated": len(d2["predicated"]),
        "d2_conditional_selects": len(d2["conditional_selects"]),
        "d2_calls": d2["calls"],
        "d2_reachable": sorted(reachable),
        "globalisel_fallback": bool(set(record.get("globalisel_fallback_functions", []))
                                    & ({fn.name} | (set() if planted("P29") else set(reachable)))),
        # the function under test and every function that it reaches through calls
        "isa_problems": d2["isa_problems"] + static.callee_isa_problems(prof, image, reachable),
        "code_size_linked": sym.size,
        "consistent": consistency[0],
        "consistency_note": consistency[1],
    })
    return record


def _consistency(sym, d2, kinds, reachable, verdict, divergence):
    """D1 and D2 must agree. A violation inside the function must start at an instruction
    on D2's list. A violation inside another function must start at a conditional or
    indirect branch of a function that this one reaches through calls that D2 lists."""
    has_candidate = bool(d2["candidates"])
    if verdict == "violation":
        at = divergence["branch_addr"]
        if at is None:
            return False, "divergence at the first instruction"
        if sym.addr <= at < sym.addr + sym.size:
            listed = {c["addr"] for c in d2["candidates"]}
            if at in listed:
                return True, "D2 lists the instruction where the traces part"
            return False, f"D2 does not list {at:#x}"
        callee = divergence.get("branch_symbol")
        if callee not in reachable:
            return False, f"traces part at {at:#x} in {callee}, which is not reached through a listed call"
        if kinds.get(at) not in ("cond_branch", "indirect"):
            return False, f"traces part at {at:#x} in {callee}, not at a conditional or indirect branch"
        return True, f"traces part inside {callee} at {at:#x}, reached through calls that D2 lists"
    if verdict == "clean":
        return True, "D1 clean" + ("" if has_candidate else ", D2 lists no candidate")
    return False, "D1 did not complete"


def run(spec, workdir=None, d3=False):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(workdir or tmp)
        image, record = build_cell(spec, work)
        record = evaluate(spec, image, record)
        objects = record.pop("_objects")
        if d3 and spec["profile"] == "x86_64":
            add_d3(record, BY_NAME[spec["function"]], objects, work)
    return finish(spec, record)


def add_d3(record, function, objects, workdir):
    """Run D3 on the objects of a cell and merge its result into the record."""
    from . import native
    record.update(native.run_d3(function, objects, workdir))
    if record["d3"] == "error":
        record["valid_reason"] = "memcheck reported an error of another kind, a fatal signal or an odd exit"
    elif record["d3_output_mismatches"]:
        record["valid_reason"] = "the native run under memcheck gave wrong outputs"
    return record


def finish(spec, record):
    """The logged record of a cell: its specification, its id, the harness version, the
    compiler, the results and the verdict of `validity`."""
    out = dict(spec)
    out["cell_id"] = cell_id(spec)
    out["harness"] = HARNESS_VERSION
    if spec.get("compiler"):
        out["compiler_version"] = toolchains.compiler_version(spec["compiler"])
        out["compiler_sha256"] = toolchains.compiler_sha256(spec["compiler"])
    out.update(record)
    out["valid"] = validity(record)
    return out


def validity(record):
    """A cell is valid when its real compiler invocation was checked (an assembled control
    has none, so its record has no cc1_checked), its code uses only
    the instructions of its profile, D2 decoded all of it, its outputs match the reference
    in D1 and, for x86-64, under Memcheck, D1 ran without error, no GlobalISel fallback
    touched the function or a function that it reaches through calls, and D3 did not end
    in an error."""
    d3_outputs_ok = not record.get("d3_output_mismatches") or planted("P24")
    d3_ok = record.get("d3") != "error" or planted("P27")
    return bool(record.get("cc1_checked", True) and not record["isa_problems"]
                and not record["output_mismatches"] and record["d1"] != "error"
                and record["outputs_checked"] > 0 and not record["globalisel_fallback"]
                and d3_ok and d3_outputs_ok)
