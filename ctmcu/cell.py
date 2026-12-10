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
VARIANT_DEFINES = {"plain": [], "asm_barrier": ["CTM_VARIANT_ASM"], "volatile_barrier": ["CTM_VARIANT_VOLATILE"]}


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


def _compare(function, ref, ret, outs):
    problems = []
    if function.returns != "void" and (ref["ret"] & 0xFFFFFFFF) != ret:
        problems.append(f"return {ret:#x} != {ref['ret'] & 0xFFFFFFFF:#x}")
    for p in function.params:
        if p.kind == "buf" and p.direction in ("out", "inout"):
            if list(ref[p.name]) != list(outs[p.name]):
                problems.append(f"buffer {p.name} differs")
    return problems


def build_cell(spec, workdir):
    """Compile or assemble and link. Returns (image, build record, object path)."""
    prof = PROFILES[spec["profile"]]
    fn = BY_NAME[spec["function"]]
    work = Path(workdir)
    record = {}
    if fn.tier == "control":
        src = ROOT / (fn.source if fn.source != "@asm" else prof.asm_source)
        obj = work / f"{fn.name}-{prof.name}.o"
        record["object_sha256"] = build.assemble(prof, src, obj)
        record["compiler"] = build.ASSEMBLER
        objects = [obj]
    elif fn.tier == "A":
        obj = work / f"{fn.name}-{prof.name}-{spec['compiler']}-{spec['level']}-{spec['variant']}.o"
        rec = build.compile_c(spec["compiler"], prof, spec["level"], ROOT / fn.source, obj,
                              extra=tuple(spec.get("extra", ())), includes=(CORPUS_INCLUDE,),
                              defines=VARIANT_DEFINES[spec["variant"]])
        record.update(rec)
        objects = [obj]
    else:
        raise ValueError(f"unknown tier for {fn.name}")
    elf = work / (objects[0].stem + ".elf")
    build.link(prof, objects, elf, fn.name, work)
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
            problems = _compare(fn, _expected(fn, use), ret, outs)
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

    consistency = _consistency(fn, sym, d2, kinds, verdict, divergence)
    lengths = [len(t) for t in traces]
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
        "d2_predicated": len(d2["predicated"]),
        "d2_conditional_selects": len(d2["conditional_selects"]),
        "d2_calls": d2["calls"],
        "isa_problems": d2["isa_problems"],
        "code_size_linked": sym.size,
        "consistent": consistency[0],
        "consistency_note": consistency[1],
    })
    return record


def _consistency(fn, sym, d2, kinds, verdict, divergence):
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
        if d2["calls"] and kinds.get(at) in ("cond_branch", "indirect"):
            return True, f"traces part inside a callee at {at:#x}, D2 lists the call"
        return False, f"traces part outside the function at {at:#x} with no listed call"
    if verdict == "clean":
        return True, "D1 clean" + ("" if has_candidate else ", D2 lists no candidate")
    return False, "D1 did not complete"


def run(spec, workdir=None):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(workdir or tmp)
        image, record = build_cell(spec, work)
        record = evaluate(spec, image, record)
    out = dict(spec)
    out["cell_id"] = cell_id(spec)
    out["harness"] = HARNESS_VERSION
    if spec.get("compiler"):
        out["compiler_version"] = toolchains.compiler_version(spec["compiler"])
        out["compiler_sha256"] = toolchains.compiler_sha256(spec["compiler"])
    out.update(record)
    out["valid"] = (record.get("cc1_checked", True) and not record["isa_problems"]
                    and not record["output_mismatches"] and record["d1"] != "error"
                    and record["outputs_checked"] > 0)
    return out
