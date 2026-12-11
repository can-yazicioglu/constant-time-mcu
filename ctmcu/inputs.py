"""Input generation for D1. Public parameters keep one fixed value. Secret parameters get
structured extremes (all zero, all one and boundary values, alternating bit patterns for
buffers), then random values from a seed that depends only on the function name, each
followed by a copy with one bit flipped in one secret (a new random value in its range
when the secret has a restricted range), then three runs in which the two secrets of each
declared pair are equal. A secret scalar whose domain has at most SMALL_DOMAIN values
takes every value of its domain in at least one run.
"""
import hashlib
import random
import time

from .plant import planted

N_RANDOM = 24
SMALL_DOMAIN = 64
ELEM_BITS = {"u8": 8, "u16": 16, "i16": 16, "u32": 32, "i32": 32, "u64": 64}


def _seed(name):
    if planted("P12"):
        return time.time_ns()
    return int.from_bytes(hashlib.sha256(f"constant-time-mcu/{name}".encode()).digest()[:8], "little")


def _scalar_domain(param):
    if param.domain == "bit":
        return 0, 1
    if param.domain.startswith("range:"):
        _, lo, hi = param.domain.split(":")
        return int(lo), int(hi)
    return 0, 0xFFFFFFFF


def _to_signed(param, v):
    if param.kind == "i32" and v >= 0x80000000:
        return v - (1 << 32)
    return v


def _elem_max(elem):
    return (1 << ELEM_BITS[elem]) - 1


def _signed_elem(elem, v):
    bits = ELEM_BITS[elem]
    if elem.startswith("i") and v >= 1 << (bits - 1):
        return v - (1 << bits)
    return v


def _random_value(rng, param):
    if param.kind == "buf":
        top = _elem_max(param.elem)
        return [_signed_elem(param.elem, rng.randint(0, top)) for _ in range(param.count)]
    lo, hi = _scalar_domain(param)
    return _to_signed(param, rng.randint(lo, hi))


def _extremes(param):
    if param.kind == "buf":
        top = _elem_max(param.elem)
        alt = [(0x5555555555555555 if i % 2 == 0 else 0xAAAAAAAAAAAAAAAA) & top for i in range(param.count)]
        return [[0] * param.count, [_signed_elem(param.elem, top)] * param.count,
                [_signed_elem(param.elem, a) for a in alt]]
    lo, hi = _scalar_domain(param)
    if param.domain == "any" and param.kind == "u32":
        vals = [0, 1, 0xFFFFFFFF, 0x80000000, 0x7FFFFFFF]
    elif param.domain == "any" and param.kind == "i32":
        vals = [0, 1, 0xFFFFFFFF, 0x80000000, 0x7FFFFFFF]
    else:
        vals = sorted({lo, hi, min(lo + 1, hi), max(hi - 1, lo)})
    return [_to_signed(param, v) for v in vals]


def _flip_bit(rng, param, value):
    if param.kind == "buf":
        bits = ELEM_BITS[param.elem]
        out = list(value)
        i = rng.randrange(param.count)
        raw = out[i] & ((1 << bits) - 1)
        raw ^= 1 << rng.randrange(bits)
        out[i] = _signed_elem(param.elem, raw)
        return out
    lo, hi = _scalar_domain(param)
    if param.domain != "any":
        return _to_signed(param, rng.randint(lo, hi))
    return _to_signed(param, (value & 0xFFFFFFFF) ^ (1 << rng.randrange(32)))


def generate(function):
    """List of dicts, one per run, mapping parameter names to values."""
    rng = random.Random(_seed(function.name))
    secrets = [p for p in function.params if p.role == "secret"]
    publics = {p.name: (p.value if p.value is not None else ([0] * p.count if p.kind == "buf" else 0))
               for p in function.params if p.role == "public"}
    runs = []

    def make(sec):
        v = dict(publics)
        if planted("P10"):
            for p in function.params:
                if p.role == "public":
                    v[p.name] = _random_value(rng, p)
        v.update(sec)
        return v

    # structured extremes: the k-th extreme of every secret parameter together
    ext = {p.name: _extremes(p) for p in secrets}
    width = max((len(e) for e in ext.values()), default=0)
    for k in range(width):
        runs.append(make({n: e[k % len(e)] for n, e in ext.items()}))
    # random values, followed each time by a copy with one bit flipped in one secret
    for _ in range(N_RANDOM // 2):
        base = {p.name: _random_value(rng, p) for p in secrets}
        runs.append(make(base))
        if secrets:
            p = rng.choice(secrets)
            flipped = dict(base)
            flipped[p.name] = _flip_bit(rng, p, base[p.name])
            runs.append(make(flipped))
    # equal and unequal pairs for comparisons
    for a, b in function.equal_pairs:
        for _ in range(3):
            base = {p.name: _random_value(rng, p) for p in secrets}
            base[b] = list(base[a]) if isinstance(base[a], list) else base[a]
            runs.append(make(base))
    # every value of a small secret domain that no run has taken yet, the other secrets random
    for p in secrets:
        if p.kind == "buf":
            continue
        lo, hi = _scalar_domain(p)
        if hi - lo + 1 > SMALL_DOMAIN:
            continue
        taken = {r[p.name] for r in runs}
        for v in range(lo, hi + 1):
            if _to_signed(p, v) not in taken:
                base = {q.name: _random_value(rng, q) for q in secrets}
                base[p.name] = _to_signed(p, v)
                runs.append(make(base))
    return runs
