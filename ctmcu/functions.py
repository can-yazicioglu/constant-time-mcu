"""The functions under test: the controls, the Tier A corpus and the replicated case.

Each entry lists its parameters (secret or public, scalar or buffer, value domain) and a
Python reference implementation with the exact C semantics. The output of every run is
checked against the reference in the same run.
"""
from dataclasses import dataclass, field

M32 = 0xFFFFFFFF
M64 = 0xFFFFFFFFFFFFFFFF


def s32(x):
    x &= M32
    return x - (1 << 32) if x & 0x80000000 else x


def s16(x):
    x &= 0xFFFF
    return x - (1 << 16) if x & 0x8000 else x


@dataclass(frozen=True)
class Param:
    name: str
    kind: str                 # u32, i32 or buf
    role: str                 # secret or public
    domain: str = "any"       # any, bit, range:lo:hi
    elem: str = "u8"          # buffers only: u8, u16, i16, u32, u64
    count: int = 0            # buffers only
    direction: str = "in"     # buffers only: in, out, inout
    value: object = None      # public parameters: the fixed value


@dataclass(frozen=True)
class Function:
    name: str
    params: tuple
    returns: str              # u32 or void
    reference: object
    mirrors: str
    source: str               # path relative to the repository, C or assembly
    equal_pairs: tuple = field(default_factory=tuple)
    tier: str = "A"


# ------------------------------------------------------------------ references

def ref_select(v):
    return {"ret": v["a"] if v["bit"] else v["b"]}


def ref_public_branch(v):
    return {"ret": (v["s"] ^ 1) if v["n"] & 0x80000000 else (v["s"] ^ 2)}


def ref_a01(v):
    m = (-(v["bit"] & 1)) & M32
    return {"ret": ((v["a"] & m) | (v["b"] & ~m)) & M32}


def ref_a02(v):
    m = (-v["ctl"]) & M32
    return {"ret": (v["b"] ^ (m & (v["a"] ^ v["b"]))) & M32}


def ref_a03(v):
    m = (-v["bit"]) & M32
    x, y = list(v["x"]), list(v["y"])
    for i in range(8):
        t = m & (x[i] ^ y[i])
        x[i] ^= t
        y[i] ^= t
    return {"ret": None, "x": x, "y": y}


def ref_a04(v):
    mask = (-(v["b"] & 0xFF)) & 0xFF
    r = [ri ^ (mask & (ri ^ xi)) for ri, xi in zip(v["r"], v["x"])]
    return {"ret": None, "r": r}


def ref_a05(v):
    q = (v["a"] ^ v["b"]) & M32
    neq = ((q | (-q & M32)) & M32) >> 31
    return {"ret": neq ^ 1}


def ref_a06(v):
    a, b = v["a"], v["b"]
    t = (a ^ ((a ^ b) | (((a - b) & M32) ^ a))) & M32
    return {"ret": (0 - (t >> 31)) & M32}


def ref_a07(v):
    a = v["a"]
    t = (~a & ((a - 1) & M32)) & M32
    return {"ret": (0 - (t >> 31)) & M32}


def ref_a08(v):
    r = 0
    for x, y in zip(v["a"], v["b"]):
        r |= x ^ y
    return {"ret": ((-r) & M64) >> 63}


def ref_a09(v):
    idx = v["idx"]
    return {"ret": v["table"][idx] if idx < 16 else 0}


def ref_a10(v):
    a = s32(v["a"]) - 3329
    mask = -1 if a < 0 else 0
    return {"ret": (a + (mask & 3329)) & M32}


def ref_a11(v):
    r = []
    for i in range(4):
        for j in range(8):
            r.append(1665 if (v["msg"][i] >> j) & 1 else 0)
    return {"ret": None, "r": r}


def ref_a12(v):
    take_y = (v["cin"] & M32) != 0
    return {"ret": None, "r": list(v["y"] if take_y else v["x"])}


def ref_a13(v):
    x0 = (v["x"][0] + v["y"][0]) & M64
    carry = 1 if x0 < v["y"][0] else 0
    x1 = (v["x"][1] + v["y"][1] + carry) & M64
    return {"ret": None, "x": [x0, x1]}


def ref_a14(v):
    carry = (0xE100000000000000 * (v["h"][1] & 1)) & M64
    return {"ret": None, "out": [((v["h"][0] >> 1) ^ carry) & M64]}


def ref_a15(v):
    a, b = s32(v["x"][0]), s32(v["y"][0])
    return {"ret": None, "x": [min(a, b)], "y": [max(a, b)]}


def ref_a16(v):
    a1 = s32(v["a1"])
    mask = -1 if (43 - a1) < 0 else 0
    return {"ret": (a1 ^ (mask & a1)) & M32}


def ref_a17(v):
    t0, t1 = v["t"]
    carry = ((-(t1 >> 63)) & M64) & 0x87
    return {"ret": None, "out": [((t0 << 1) & M64) ^ carry, ((t1 << 1) | (t0 >> 63)) & M64]}


def ref_poly_frommsg(v):
    r = []
    for byte in v["msg"]:
        for j in range(8):
            r.append(1665 if (byte >> j) & 1 else 0)
    return {"ret": None, "r": r}


# ------------------------------------------------------------------ declarations

S = "secret"
P = "public"

SELECT_PARAMS = (Param("bit", "u32", S, "bit"), Param("a", "u32", P, value=0x11111111),
                 Param("b", "u32", P, value=0x22222222))

CONTROLS = (
    Function("ctl_secret_branch", SELECT_PARAMS, "u32", ref_select, "control", "@asm", tier="control"),
    Function("ctl_branchless_select", SELECT_PARAMS, "u32", ref_select, "control", "@asm", tier="control"),
    Function("ctl_public_branch", (Param("s", "u32", S), Param("n", "u32", P, value=7)), "u32",
             ref_public_branch, "control", "@asm", tier="control"),
    Function("ctl_it_select", SELECT_PARAMS, "u32", ref_select, "control", "controls/arm_it.S", tier="control"),
    Function("ctl_it_return", SELECT_PARAMS, "u32", ref_select, "control", "controls/arm_it.S", tier="control"),
    Function("ctl_cmov_select", SELECT_PARAMS, "u32", ref_select, "control", "controls/x86_64.S", tier="control"),
    Function("ctl_secret_indirect_jump", SELECT_PARAMS, "u32", ref_select, "control", "controls/x86_64.S",
             tier="control"),
    Function("ctl_secret_load", SELECT_PARAMS, "u32", ref_select, "control", "controls/x86_64.S", tier="control"),
)

TIER_A = (
    Function("ct_sel_and_or", (Param("bit", "u32", S), Param("a", "u32", S), Param("b", "u32", S)), "u32",
             ref_a01, "S1 Figure 1(b), BoringSSL constant_time_select_w", "corpus/tierA/a01_sel_and_or.c"),
    Function("ct_sel_xor", (Param("ctl", "u32", S, "bit"), Param("a", "u32", S), Param("b", "u32", S)), "u32",
             ref_a02, "BearSSL MUX", "corpus/tierA/a02_sel_xor.c"),
    Function("ct_cswap", (Param("bit", "u32", S, "bit"), Param("x", "buf", S, elem="u32", count=8, direction="inout"),
                          Param("y", "buf", S, elem="u32", count=8, direction="inout")), "void",
             ref_a03, "RFC 7748 Section 5 cswap", "corpus/tierA/a03_cswap.c", equal_pairs=(("x", "y"),)),
    Function("ct_cmov_buf", (Param("r", "buf", S, elem="u8", count=32, direction="inout"),
                             Param("x", "buf", S, elem="u8", count=32), Param("b", "u32", S, "bit")), "void",
             ref_a04, "Kyber reference cmov", "corpus/tierA/a04_cmov_buf.c", equal_pairs=(("r", "x"),)),
    Function("ct_eq", (Param("a", "u32", S), Param("b", "u32", S)), "u32",
             ref_a05, "BearSSL EQ", "corpus/tierA/a05_eq.c", equal_pairs=(("a", "b"),)),
    Function("ct_lt_mask", (Param("a", "u32", S), Param("b", "u32", S)), "u32",
             ref_a06, "BoringSSL constant_time_lt_w", "corpus/tierA/a06_lt_mask.c", equal_pairs=(("a", "b"),)),
    Function("ct_is_zero_mask", (Param("a", "u32", S),), "u32",
             ref_a07, "BoringSSL constant_time_is_zero_w", "corpus/tierA/a07_is_zero.c"),
    Function("ct_verify", (Param("a", "buf", S, elem="u8", count=32), Param("b", "buf", S, elem="u8", count=32)), "u32",
             ref_a08, "Kyber reference verify", "corpus/tierA/a08_verify.c", equal_pairs=(("a", "b"),)),
    Function("ct_table_scan", (Param("table", "buf", S, elem="u32", count=16), Param("idx", "u32", S, "range:0:15")), "u32",
             ref_a09, "S3 Figure 3 (BearSSL table access)", "corpus/tierA/a09_table_scan.c"),
    Function("ct_csubq", (Param("a", "i32", S, "range:0:6657"),), "u32",
             ref_a10, "S4 Table 10 (Libgcrypt Kyber), Kyber reference csubq", "corpus/tierA/a10_csubq.c"),
    Function("ct_frommsg_bits", (Param("r", "buf", P, elem="i16", count=32, direction="out"),
                                 Param("msg", "buf", S, elem="u8", count=4)), "void",
             ref_a11, "Kyber reference poly_frommsg before 3 June 2024", "corpus/tierA/a11_frommsg_bits.c"),
    Function("ct_cmovznz_u64", (Param("cin", "u32", S), Param("x", "buf", S, elem="u64", count=4),
                                Param("y", "buf", S, elem="u64", count=4),
                                Param("r", "buf", P, elem="u64", count=4, direction="out")), "void",
             ref_a12, "HACL* cmovznz4 (S1 Section 6.1)", "corpus/tierA/a12_cmovznz_u64.c"),
    Function("ct_add128", (Param("x", "buf", S, elem="u64", count=2, direction="inout"),
                           Param("y", "buf", S, elem="u64", count=2)), "void",
             ref_a13, "Botan 128-bit type (S1 Section 6.2)", "corpus/tierA/a13_add128.c"),
    Function("ct_ghash_halve", (Param("h", "buf", S, elem="u64", count=2),
                                Param("out", "buf", P, elem="u64", count=1, direction="out")), "void",
             ref_a14, "Botan GHASH (S1 Section 6.2)", "corpus/tierA/a14_ghash_halve.c"),
    Function("ct_minmax", (Param("x", "buf", S, elem="i32", count=1, direction="inout"),
                           Param("y", "buf", S, elem="i32", count=1, direction="inout")), "void",
             ref_a15, "HAETAE minmax (S5 thread, reply of 15 July 2024)", "corpus/tierA/a15_minmax.c", equal_pairs=(("x", "y"),)),
    Function("ct_decompose_wrap", (Param("a1", "i32", S, "range:0:44"),), "u32",
             ref_a16, "S4 Table 7 (ML-DSA decompose)", "corpus/tierA/a16_decompose_wrap.c"),
    Function("ct_xts_double", (Param("t", "buf", S, elem="u64", count=2),
                               Param("out", "buf", P, elem="u64", count=2, direction="out")), "void",
             ref_a17, "S4 Table 10 (Libgcrypt XTS)", "corpus/tierA/a17_xts_double.c"),
)

KYBER_FROMMSG = Function(
    "pqcrystals_kyber512_ref_poly_frommsg",
    (Param("r", "buf", P, elem="i16", count=256, direction="out"), Param("msg", "buf", S, elem="u8", count=32)),
    "void", ref_poly_frommsg, "Clangover (S5)", "@kyber", tier="case")

BY_NAME = {f.name: f for f in CONTROLS + TIER_A + (KYBER_FROMMSG,)}
