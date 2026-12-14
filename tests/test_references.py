"""The Python references must match an independent, plain description of what each
function computes. If a reference were wrong, the output check would compare the
compiled code against the wrong values. The module also tests the inputs of D1 (the public
values that stay fixed, the declared pairs, the bit flips, the redraw of a restricted secret
and the structured extremes that come first) and the trace functions `normalise` and
`first_divergence`."""
import random

import pytest

from ctmcu import functions as F
from ctmcu.emulate import first_divergence, normalise
from ctmcu.inputs import generate

R = random.Random(20261210)
M32, M64 = F.M32, F.M64


def u32s(n=300):
    base = [0, 1, 2, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFE, 0xFFFFFFFF]
    return base + [R.getrandbits(32) for _ in range(n)]


def test_select_family():
    for a in u32s(50):
        for b in (0, a, 0xDEADBEEF):
            for bit in (0, 1):
                want = a if bit else b
                assert F.ref_select({"bit": bit, "a": a, "b": b})["ret"] == want
                assert F.ref_a01({"bit": bit, "a": a, "b": b})["ret"] == want
                assert F.ref_a02({"ctl": bit, "a": a, "b": b})["ret"] == want


def test_a01_uses_only_lowest_bit():
    assert F.ref_a01({"bit": 2, "a": 5, "b": 9})["ret"] == 9
    assert F.ref_a01({"bit": 3, "a": 5, "b": 9})["ret"] == 5


def test_comparisons():
    for a in u32s(200):
        for b in (a, R.getrandbits(32), (a + 1) & M32):
            assert F.ref_a05({"a": a, "b": b})["ret"] == int(a == b)
            assert F.ref_a06({"a": a, "b": b})["ret"] == (M32 if a < b else 0)
        assert F.ref_a07({"a": a})["ret"] == (M32 if a == 0 else 0)


def test_buffers():
    for _ in range(100):
        a = [R.getrandbits(8) for _ in range(32)]
        b = list(a) if R.random() < 0.5 else [R.getrandbits(8) for _ in range(32)]
        assert F.ref_a08({"a": a, "b": b})["ret"] == int(a != b)
        x, y = [R.getrandbits(32) for _ in range(8)], [R.getrandbits(32) for _ in range(8)]
        out = F.ref_a03({"bit": 1, "x": x, "y": y})
        assert out["x"] == y and out["y"] == x
        out = F.ref_a03({"bit": 0, "x": x, "y": y})
        assert out["x"] == x and out["y"] == y
        r, s = [R.getrandbits(8) for _ in range(32)], [R.getrandbits(8) for _ in range(32)]
        assert F.ref_a04({"r": r, "x": s, "b": 1})["r"] == s
        assert F.ref_a04({"r": r, "x": s, "b": 0})["r"] == r


def test_table_and_arithmetic():
    table = [R.getrandbits(32) for _ in range(16)]
    for idx in range(16):
        assert F.ref_a09({"table": table, "idx": idx})["ret"] == table[idx]
    for a in range(0, 6658):
        want = a - 3329 if a >= 3329 else a
        assert F.ref_a10({"a": a})["ret"] == want & M32
    for a1 in range(0, 45):
        assert F.ref_a16({"a1": a1})["ret"] == (0 if a1 == 44 else a1)


def test_minmax_reads_words_as_signed():
    """The reference returns min and max by definition. What it can get wrong is reading
    a 32-bit word given as unsigned, so the words here are given that way."""
    cases = [(0xFFFFFFFF, 1, -1, 1), (0x80000000, 0x7FFFFFFF, -2**31, 2**31 - 1), (5, 0xFFFFFFFB, -5, 5)]
    for a, b, lo, hi in cases:
        out = F.ref_a15({"x": [a], "y": [b]})
        assert out["x"] == [lo] and out["y"] == [hi]


def test_wide_words():
    for _ in range(300):
        x = [R.getrandbits(64), R.getrandbits(64)]
        y = [R.getrandbits(64), R.getrandbits(64)]
        total = ((x[1] << 64) | x[0]) + ((y[1] << 64) | y[0])
        out = F.ref_a13({"x": x, "y": y})["x"]
        assert (out[1] << 64) | out[0] == total & ((1 << 128) - 1)
        h = [R.getrandbits(64), R.getrandbits(64)]
        want = (h[0] >> 1) ^ (0xE100000000000000 if h[1] & 1 else 0)
        assert F.ref_a14({"h": h})["out"] == [want]
        t = [R.getrandbits(64), R.getrandbits(64)]
        v = (t[1] << 64) | t[0]
        dbl = (v << 1) & ((1 << 128) - 1)
        if v >> 127:
            dbl ^= 0x87
        out = F.ref_a17({"t": t})["out"]
        assert (out[1] << 64) | out[0] == dbl
        cin = R.getrandbits(32) if R.random() < 0.7 else 0
        xs, ys = [R.getrandbits(64) for _ in range(4)], [R.getrandbits(64) for _ in range(4)]
        assert F.ref_a12({"cin": cin, "x": xs, "y": ys})["r"] == (ys if cin else xs)


def test_frommsg():
    msg = [R.getrandbits(8) for _ in range(32)]
    bits = [(msg[i // 8] >> (i % 8)) & 1 for i in range(256)]
    assert F.ref_poly_frommsg({"msg": msg})["r"] == [1665 * b for b in bits]
    assert F.ref_a11({"msg": msg[:4]})["r"] == [1665 * b for b in bits[:32]]


def test_normalise_inserts_it_block():
    raw_taken = [0x10, 0x12, 0x14, 0x18]          # IT at 0x12 predicates 0x14 and 0x16
    raw_other = [0x10, 0x12, 0x16, 0x18]
    blocks = {0x12: [0x14, 0x16]}
    assert normalise(raw_taken, blocks) == normalise(raw_other, blocks) == [0x10, 0x12, 0x14, 0x16, 0x18]
    assert first_divergence(raw_taken, raw_other) == 2


def test_first_divergence_length():
    assert first_divergence([1, 2, 3], [1, 2, 3]) is None
    assert first_divergence([1, 2, 3], [1, 2]) == 2
    assert first_divergence([1, 2], [1, 3]) == 1


@pytest.mark.parametrize("fn", F.CONTROLS + F.TIER_A, ids=lambda f: f.name)
def test_inputs_keep_publics_fixed_and_cover_pairs(fn):
    runs = generate(fn)
    assert len(runs) >= 20
    for p in fn.params:
        if p.role == "public":
            assert all(r[p.name] == runs[0][p.name] for r in runs)
    for a, b in fn.equal_pairs:
        assert any(r[a] == r[b] for r in runs)
        assert any(r[a] != r[b] for r in runs)
    for p in fn.params:
        if p.role == "secret":
            assert len({str(r[p.name]) for r in runs}) > 1


def _width(fn):
    # the number of structured extremes, which come first
    from ctmcu import inputs
    return max((len(inputs._extremes(p)) for p in fn.params if p.role == "secret"), default=0)


def _mask(p):
    from ctmcu.inputs import ELEM_BITS
    return (1 << (ELEM_BITS[p.elem] if p.kind == "buf" else 32)) - 1


FLIP_FUNCTIONS = [f for f in F.CONTROLS + F.TIER_A
                  if any(p.role == "secret" for p in f.params)
                  and all(p.kind == "buf" or p.domain == "any" for p in f.params if p.role == "secret")]


@pytest.mark.parametrize("fn", FLIP_FUNCTIONS, ids=lambda f: f.name)
def test_random_runs_come_with_one_bit_flipped(fn):
    # each random run is followed by a copy in which exactly one bit of one secret differs
    from ctmcu.inputs import N_RANDOM
    runs, w = generate(fn), _width(fn)
    secrets = [p for p in fn.params if p.role == "secret"]
    for i in range(N_RANDOM // 2):
        a, b = runs[w + 2 * i], runs[w + 2 * i + 1]
        bits = 0
        for p in secrets:
            x, y = a[p.name], b[p.name]
            pairs = zip(x, y) if isinstance(x, list) else [(x, y)]
            bits += sum(bin((u ^ v) & _mask(p)).count("1") for u, v in pairs)
        assert bits == 1, (fn.name, i)


@pytest.mark.parametrize("fn", [f for f in F.TIER_A if f.equal_pairs], ids=lambda f: f.name)
def test_declared_pairs_get_their_own_runs(fn):
    # three runs per declared pair right after the random runs, with the pair equal
    from ctmcu.inputs import N_RANDOM
    runs, w = generate(fn), _width(fn)
    block = runs[w + N_RANDOM: w + N_RANDOM + 3 * len(fn.equal_pairs)]
    assert len(block) == 3 * len(fn.equal_pairs)
    for k, (a, b) in enumerate(fn.equal_pairs):
        assert all(r[a] == r[b] for r in block[3 * k: 3 * k + 3]), (fn.name, a, b)


def test_restricted_secrets_are_drawn_again():
    # a secret with a restricted range gets a new value from its range instead of a flipped bit
    from ctmcu import inputs
    rng = random.Random(20261211)
    for p, start in ((F.Param("x", "u32", "secret", domain="range:0:15"), 7), (F.Param("b", "u32", "secret", domain="bit"), 1)):
        lo, hi = (0, 15) if p.domain != "bit" else (0, 1)
        values = [inputs._flip_bit(rng, p, start) for _ in range(64)]
        # drawn at random: inside the range, and more than one value over 64 draws
        assert all(lo <= v <= hi for v in values) and len(set(values)) >= min(4, hi - lo + 1)



def test_structured_extremes_come_first():
    # all zeros, all ones and, for a buffer, alternating bit patterns (0x55 and 0xAA in
    # turn), and for a scalar of any value 0, 1, all ones, the sign bit and the largest
    # positive value, written out here, in the first runs
    from ctmcu import inputs
    verify = F.BY_NAME["ct_verify"]
    a = [p for p in verify.params if p.name == "a"][0]
    alt = [0x55 if i % 2 == 0 else 0xAA for i in range(32)]
    assert inputs._extremes(a) == [[0] * 32, [0xFF] * 32, alt]
    x = [p for p in F.BY_NAME["ct_cmovznz_u64"].params if p.name == "x"][0]
    assert inputs._extremes(x) == [[0] * 4, [M64] * 4, [0x5555555555555555, 0xAAAAAAAAAAAAAAAA] * 2]
    eq = F.BY_NAME["ct_eq"]
    a32 = [p for p in eq.params if p.name == "a"][0]
    assert inputs._extremes(a32) == [0, 1, 0xFFFFFFFF, 0x80000000, 0x7FFFFFFF]
    assert [r["a"] for r in generate(verify)[:3]] == [[0] * 32, [0xFF] * 32, alt]
    assert [r["a"] for r in generate(eq)[:5]] == [0, 1, 0xFFFFFFFF, 0x80000000, 0x7FFFFFFF]
