"""Unit tests of the checks of scripts/gate_checks.py, of the runner that logs them and of
scripts/ci_check.py, which CI and gate 6 run. Each check must pass on clean stand-ins (logs,
files or the result of a command) and fail when one of its clauses breaks, so that no
clause holds only because the repository is clean. The planted recompute faults are tested
in tests/test_harness.py."""
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
POST = "kyber-9b8d306"


@pytest.fixture
def gates(monkeypatch):
    spec = importlib.util.spec_from_file_location("gate_checks", ROOT / "scripts" / "gate_checks.py")
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    # the recompute check passes, the matrices name exactly the cells c0 to c2, and RQ3
    # counts as many present cells as its log holds
    monkeypatch.setattr(g, "_recompute", lambda check=True, plant=None: subprocess.CompletedProcess(
        [], 0, stdout="recompute: PASS\n", stderr=""))
    monkeypatch.setattr(g, "_spec_ids", lambda specs: {"c0", "c1", "c2"})
    monkeypatch.setattr(g, "_recompute_more", lambda: SimpleNamespace(
        stats=lambda root: {"rq3_present": len(g._rq3_records()), "rq3_expected_cells": 3}))
    return g


def cell(gates, i, **kw):
    """A valid and consistent cell of the current harness, with a checked output in each run."""
    return dict({"cell_id": f"c{i}", "harness": gates._harness_version(), "valid": True, "consistent": True,
                 "d1": "clean", "d1_runs": 30, "outputs_checked": 30, "output_mismatches": [], "d1_errors": [],
                 "cc1_checked": True, "cc1_problems": [], "isa_problems": [], "function": "f", "profile": "m4",
                 "compiler": "c", "level": f"-O{i + 1}", "code": "kyber-b628ba7"}, **kw)


def judge(gates, monkeypatch, check, log, recs):
    monkeypatch.setattr(gates, log, lambda: recs)
    return getattr(gates, check)()[0]


# a wrong output, a D1 error, a faulting run, a run without a checked output, a cell without
# runs and a cell of an older harness, each read from its own field, and an invalid cell
D1_BREAKS = [{"valid": False}, {"output_mismatches": ["run 1: ret 1, want 2"]}, {"d1_errors": ["run 2: fault"]},
             {"d1": "error"}, {"outputs_checked": 0}, {"outputs_checked": 29}, {"outputs_checked": 0, "d1_runs": 0},
             {"harness": "0.0.1"}]


@pytest.mark.parametrize("check, log, more", [
    ("g2_matrix_complete_and_valid", "_rq2_records", []),
    ("g3_cases_complete_and_valid", "_rq1_records", [{"d3_output_mismatches": 2}, {"d3": "error"}]),
    ("g4_protections_complete_and_valid", "_rq3_records",
     [{"consistent": False}, {"isa_problems": ["mul is not in ARMv6-M"]}, {"cc1_checked": False}])])
def test_the_checks_of_complete_and_valid_logs(gates, monkeypatch, check, log, more):
    good = [cell(gates, i) for i in range(3)]
    assert judge(gates, monkeypatch, check, log, good)
    for change in D1_BREAKS + more:
        assert not judge(gates, monkeypatch, check, log, [good[0], dict(good[1], **change), good[2]]), change
    # a missing cell, a cell twice, and a cell twice in place of a missing one
    assert not judge(gates, monkeypatch, check, log, good[:2])
    assert not judge(gates, monkeypatch, check, log, good + [good[0]])
    assert not judge(gates, monkeypatch, check, log, good[:2] + [good[0]])


def test_gate_2_needs_the_recompute_check(gates, monkeypatch):
    monkeypatch.setattr(gates, "_recompute", lambda check=True, plant=None: subprocess.CompletedProcess(
        [], 1, stdout="recompute: FAIL\n", stderr=""))
    assert not judge(gates, monkeypatch, "g2_matrix_complete_and_valid", "_rq2_records",
                     [cell(gates, i) for i in range(3)])


def test_gate_4_needs_every_rq3_cell_present(gates, monkeypatch):
    monkeypatch.setattr(gates, "_recompute_more", lambda: SimpleNamespace(
        stats=lambda root: {"rq3_present": 2, "rq3_expected_cells": 3}))
    assert not judge(gates, monkeypatch, "g4_protections_complete_and_valid", "_rq3_records",
                     [cell(gates, i) for i in range(3)])


@pytest.mark.parametrize("check, log, breaks", [
    ("g2_d1_d2_consistent", "_rq2_records", [{"consistent": False}]),
    ("g2_real_flags", "_rq2_records", [{"cc1_checked": False}, {"isa_problems": ["mul is not in ARMv6-M"]}]),
    ("g3_consistent_and_real_flags", "_rq1_records",
     [{"consistent": False}, {"cc1_checked": False}, {"cc1_problems": ["-O0"]}, {"isa_problems": ["czero.eqz"]},
      {"globalisel_fallback": True}])])
def test_the_checks_of_consistency_flags_and_instruction_sets(gates, monkeypatch, check, log, breaks):
    good = [cell(gates, i) for i in range(3)]
    assert judge(gates, monkeypatch, check, log, good)
    for change in breaks:
        assert not judge(gates, monkeypatch, check, log, [good[0], dict(good[1], **change), good[2]]), change


def test_gate_3_reads_where_globalisel_fell_back(gates, monkeypatch):
    # a fallback only in other functions of the file is allowed, and an empty log fails
    good = [cell(gates, 0), cell(gates, 1, globalisel_fallback_functions=["pqcrystals_kyber512_ref_invntt"])]
    assert judge(gates, monkeypatch, "g3_consistent_and_real_flags", "_rq1_records", good)
    assert not judge(gates, monkeypatch, "g3_consistent_and_real_flags", "_rq1_records", [])


def test_gate_3_d1_and_d3_agree(gates, monkeypatch):
    # D1 and D3 agree where D1 reports a violation and D3 flags, or both are clean, with as
    # many D3 runs as D1 runs. A D3 error is no agreement, and a log without x86-64 cells fails.
    def x(i, d1, d3, **kw):
        return cell(gates, i, **dict({"profile": "x86_64", "d1": d1, "d3": d3, "d3_runs": 30}, **kw))
    good = [x(0, "violation", "flagged"), x(1, "clean", "clean"), cell(gates, 2, d1="violation")]
    assert judge(gates, monkeypatch, "g3_d1_d3_agree", "_rq1_records", good)
    for bad in (x(3, "violation", "clean"), x(3, "clean", "flagged"), x(3, "clean", "error"),
                x(3, "violation", "error"), x(3, "error", "error"), x(3, "clean", "clean", d3_runs=29)):
        assert not judge(gates, monkeypatch, "g3_d1_d3_agree", "_rq1_records", good + [bad]), bad
    assert not judge(gates, monkeypatch, "g3_d1_d3_agree", "_rq1_records", good[2:])


def test_gate_3_post_fix_cells_are_clean(gates, monkeypatch):
    # every post-fix cell must be clean in D1 and not flagged by D3, a pre-fix violation does
    # not count, and a log without post-fix cells fails
    good = [cell(gates, 0, code=POST), cell(gates, 1, code=POST, profile="x86_64", d3="clean"),
            cell(gates, 2, d1="violation", d3="flagged")]
    assert judge(gates, monkeypatch, "g3_no_private_finding", "_rq1_records", good)
    for change in ({"d1": "violation"}, {"d1": "error"}, {"d3": "flagged"}):
        assert not judge(gates, monkeypatch, "g3_no_private_finding", "_rq1_records",
                         [good[0], dict(good[1], **change), good[2]]), change
    assert not judge(gates, monkeypatch, "g3_no_private_finding", "_rq1_records", good[2:])


def test_gate_4_takes_the_functions_that_break(gates, monkeypatch, tmp_path):
    good = [cell(gates, 0, function="f", d1="violation"), cell(gates, 1, function="g", d1="violation"),
            cell(gates, 2, function="g"), cell(gates, 3, function="h")]
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "matrix.json").write_text(json.dumps(
        {"rq2": {"functions": ["f", "g", "h"]}, "rq3": {"functions": ["f", "g"]}}))
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    assert judge(gates, monkeypatch, "g4_functions_are_the_breaking_ones", "_rq2_records", good)
    # a function that breaks but is missing from RQ3, and an RQ3 function that never breaks
    assert not judge(gates, monkeypatch, "g4_functions_are_the_breaking_ones", "_rq2_records",
                     good[:3] + [dict(good[3], d1="violation")])
    assert not judge(gates, monkeypatch, "g4_functions_are_the_breaking_ones", "_rq2_records",
                     [good[0], dict(good[1], d1="clean")] + good[2:])


# the options and defines of each variant as docs/background.md gives them
OPTIONS = {"flags_gm": ["--disable-cgp-select2branch=true", "--unswitch-threshold=1"],
           "flags_gm_ctgrep": ["--disable-cgp-select2branch=true", "--unswitch-threshold=1",
                               "--disable-select-optimize=true", "--fast-isel=false"]}
DEFINES = {"asm_barrier": "CTM_VARIANT_ASM", "asm_volatile_barrier": "CTM_VARIANT_ASM_VOLATILE",
           "volatile_barrier": "CTM_VARIANT_VOLATILE"}


def test_gate_4_reads_the_options_and_defines_of_each_variant(gates, monkeypatch):
    def x(i, variant, options=None, define=None, more=(), compiler="c"):
        cc1 = ["-O2"] + [a for o in (OPTIONS.get(variant, []) if options is None else options) for a in ("-mllvm", o)]
        define = DEFINES.get(variant) if define is None else define
        return cell(gates, i, variant=variant, compiler=compiler,
                    cc1_codegen=cc1 + (["-D", define] if define else []) + list(more))
    # a barrier variant keeps the vectorisation of its level, and clang 15.0.6 adds one benign
    # -mllvm option to every cell
    good = [x(i, v) for i, v in enumerate(list(OPTIONS) + list(DEFINES))] + [x(5, "asm_barrier", more=["-vectorize-loops"])]
    benign = ["-mllvm", "-treat-scalable-fixed-error-as-warning"]
    good += [x(6, v, more=benign, compiler="llvm-15.0.6") for v in ("flags_gm", "volatile_barrier")]
    assert judge(gates, monkeypatch, "g4_variants_reach_the_compiler", "_rq3_records", good)
    # each option of each flag variant left out in turn, and vectorisation left on in each
    breaks = [x(9, v, options=[o for o in OPTIONS[v] if o != left]) for v in OPTIONS for left in OPTIONS[v]]
    breaks += [x(9, v, more=["-vectorize-loops"]) for v in OPTIONS]
    # an option of another variant, one that no variant asks for, an option twice, the benign
    # option of clang 15.0.6 in a cell of another compiler, and a second define
    breaks += [x(9, "flags_gm", more=["-mllvm", "--fast-isel=false"]), x(9, "asm_barrier", options=OPTIONS["flags_gm"]),
               x(9, "volatile_barrier", more=["-mllvm", "-foo"]), x(9, "flags_gm", more=["-mllvm", "--unswitch-threshold=1"]),
               x(9, "flags_gm", more=benign, compiler="llvm-23.1.7"), x(9, "asm_barrier", more=["-D", "CTM_VARIANT_ASM"]),
               x(9, "asm_barrier", more=["-D", "CTM_VARIANT_VOLATILE"])]
    breaks += [x(9, "flags_gm", define="CTM_VARIANT_ASM"),
              x(9, "asm_barrier", define="CTM_VARIANT_ASM_VOLATILE"),
              x(9, "volatile_barrier", define=""),
              x(9, "asm_barrier", more=["-mllvm", "--x86-cmov-converter=false"])]
    for bad in breaks:
        assert not judge(gates, monkeypatch, "g4_variants_reach_the_compiler", "_rq3_records", good + [bad]), bad


def test_gate_4_volatile_barrier_changes_the_object(gates, monkeypatch):
    plain = [cell(gates, i, object_sha256=f"p{i}") for i in range(2)]
    vol = [cell(gates, i, variant="volatile_barrier", object_sha256=f"v{i}") for i in range(2)]
    monkeypatch.setattr(gates, "_rq2_records", lambda: plain)
    assert judge(gates, monkeypatch, "g4_volatile_barrier_changes_code", "_rq3_records", vol)
    assert not judge(gates, monkeypatch, "g4_volatile_barrier_changes_code", "_rq3_records",
                     [vol[0], dict(vol[1], object_sha256="p1")])
    assert not judge(gates, monkeypatch, "g4_volatile_barrier_changes_code", "_rq3_records",
                     [dict(v, variant="asm_barrier") for v in vol])


def test_gate_3_needs_every_sourced_expectation_reproduced(gates, monkeypatch):
    for groups, ok in (({"reproduced": ["E1"], "no expectation": ["E8"]}, True),
                       ({"reproduced": ["E1"], "differs": ["E2"]}, False), ({"no expectation": ["E8"]}, False)):
        monkeypatch.setattr(gates, "_recompute_more", lambda groups=groups: SimpleNamespace(by_status=lambda root: groups))
        assert gates.g3_expectations()[0] == ok, groups


@pytest.mark.parametrize("check, matrix, log", [("g2_two_runs_identical", "rq2", "results/cells.jsonl"),
                                                ("g3_two_runs_identical", "rq1", "results/cases.jsonl"),
                                                ("g4_two_runs_identical", "rq3", "results/protections.jsonl")])
def test_the_second_run_of_a_matrix_must_match_its_log(gates, monkeypatch, check, matrix, log):
    # the matrix runs again into a file of its own, which must compare equal to the log
    calls = []

    def run(cmd, **kw):
        calls.append(cmd)
        code = codes["compare" if "compare" in cmd else "matrix"]
        return subprocess.CompletedProcess(cmd, code, stdout="compare: IDENTICAL\n", stderr="")
    monkeypatch.setattr(gates, "run", run)
    for codes, ok in (({"matrix": 0, "compare": 0}, True), ({"matrix": 1, "compare": 0}, False),
                      ({"matrix": 0, "compare": 1}, False)):
        assert getattr(gates, check)()[0] == ok, codes
    first, second = (c[c.index("scripts/ctm.py") + 1:] for c in calls[:2])
    assert first[:2] == ["matrix", matrix] and second[:3] == ["compare", matrix, log]
    assert second[3] == first[first.index("--out") + 1]


def test_gate_0_needs_a_mark_for_every_source(gates, monkeypatch, tmp_path):
    (tmp_path / "docs").mkdir()
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    page = tmp_path / "docs" / "sources.md"
    good = "# Sources\n\n### S1. A\n\n- Mark: **read in full**.\n\n### S2. B\n\n- Mark: **not read**.\n"
    page.write_text(good)
    assert gates.g0_sources_marked()[0]
    for bad in (good.replace("**not read**", "**skimmed**"), good + "\n### S3. C\n\n- Opened: 1 Dec.\n", "# Sources\n"):
        page.write_text(bad)
        assert not gates.g0_sources_marked()[0], bad


def test_gate_0_needs_every_section_of_the_background(gates, monkeypatch, tmp_path):
    (tmp_path / "docs").mkdir()
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    need = ["## S1.", "## S2.", "## S3.", "## S4.", "## What this repository replicates and what it extends",
            "## Points this repository is unsure about"]
    page = tmp_path / "docs" / "background.md"
    page.write_text("\n\n".join(need) + "\n")
    assert gates.g0_background()[0]
    for n in need:
        page.write_text("\n\n".join(x for x in need if x != n) + "\n")
        assert not gates.g0_background()[0], n


def test_gate_0_needs_the_expectations_committed(gates, monkeypatch, tmp_path):
    # git must track both files of expectations, and each must be valid JSON
    assert gates.tracked("config/expected_cases.json") and not gates.tracked("config/no_such_file.json")
    (tmp_path / "config").mkdir()
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    for name in ("expected_controls.json", "expected_cases.json"):
        (tmp_path / "config" / name).write_text("{}")
    untracked = set()
    monkeypatch.setattr(gates, "tracked", lambda path: path not in untracked)
    assert gates.g0_expectations_committed()[0]
    for name in ("config/expected_controls.json", "config/expected_cases.json"):
        untracked = {name}
        assert not gates.g0_expectations_committed()[0], name
    untracked = set()
    (tmp_path / "config" / "expected_cases.json").write_text("{")
    with pytest.raises(json.JSONDecodeError):
        gates.g0_expectations_committed()


def test_gate_0_hashes_every_pinned_archive_and_file(gates, monkeypatch, tmp_path):
    from ctmcu import toolchains
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "toolchains.json").write_text(json.dumps(
        {"toolchains": {"rel": {"kind": "release", "sha256": "aa"}, "sys": {"kind": "system", "libraries": {"l1": "x", "l2": "y"}}},
         "tools": {"ld": {}, "objdump": {}}}))
    info = tmp_path / "third_party" / "toolchains" / "rel" / "TOOLCHAIN.json"
    info.parent.mkdir(parents=True)
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    # two files for each toolchain (the compiler and its headers), the libraries of the
    # system compiler, and each tool
    problems, files = [], ["f"] * 8
    monkeypatch.setattr(toolchains, "pin_problems", lambda names=None: problems)
    monkeypatch.setattr(toolchains, "pinned_files", lambda names=None: files)
    info.write_text(json.dumps({"archive_sha256": "aa"}))
    assert gates.g0_toolchains_pinned()[0]
    info.write_text(json.dumps({"archive_sha256": "bb"}))
    assert not gates.g0_toolchains_pinned()[0]
    info.unlink()
    assert not gates.g0_toolchains_pinned()[0]
    info.write_text(json.dumps({"archive_sha256": "aa"}))
    problems = ["ld"]
    assert not gates.g0_toolchains_pinned()[0]
    problems, files = [], ["f"] * 7
    assert not gates.g0_toolchains_pinned()[0]


def test_gate_0_hashes_every_fetched_source(gates, monkeypatch, tmp_path):
    # two sources of two files each and two barrier headers: a file that changed or is missing
    # fails the check and is named, whichever it is, the last file of the last source included
    def sha(b):
        return hashlib.sha256(b).hexdigest()
    data = {"k1/ref/a.c": b"a", "k1/ref/b.c": b"b", "k2/ref/a.c": b"c", "k2/ref/b.c": b"d", "b1": b"e", "b2": b"f"}
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "sources.json").write_text(json.dumps(
        {"kyber": {k: {"files": {f"ref/{n}": sha(data[f"{k}/ref/{n}"]) for n in ("a.c", "b.c")}} for k in ("k1", "k2")},
         "barriers": {b: {"url": f"https://example.org/{b}/file.h", "sha256": sha(data[b])} for b in ("b1", "b2")}}))
    sources = tmp_path / "third_party" / "sources"
    paths = {name: sources / "barriers" / name / "file.h" if name in ("b1", "b2") else sources / name for name in data}
    for name, path in paths.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data[name])
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    assert gates.g0_sources_pinned() == (True, "not matching: none")
    for name, path in paths.items():
        path.write_bytes(data[name].upper())
        assert gates.g0_sources_pinned() == (False, f"not matching: ['{name}']"), name
        path.unlink()
        assert gates.g0_sources_pinned() == (False, f"not matching: ['{name}']"), name
        path.write_bytes(data[name])


@pytest.mark.parametrize("check, words", [("g0_prose", ["scripts/prose_check.py"]), ("g1_prose", ["scripts/prose_check.py"]),
                                          ("g1_unit_tests", ["pytest", "tests"]),
                                          ("g1_lint", ["ruff", "ctmcu", "scripts", "tests", "E,F,W"]),
                                          ("g6_primer_listing", ["scripts/primer_listing.py", "--check"]),
                                          ("g6_ci_checks", ["scripts/ci_check.py"])])
def test_the_checks_that_run_a_command_need_it_to_pass(gates, monkeypatch, check, words):
    calls = []
    for code, ok in ((0, True), (1, False)):
        monkeypatch.setattr(gates, "run", lambda cmd, code=code, **kw: calls.append(cmd) or subprocess.CompletedProcess(
            cmd, code, stdout="last line\n", stderr=""))
        assert getattr(gates, check)()[0] == ok
    assert all(any(w in str(a) for a in calls[0]) for w in words)


def test_gate_1_needs_every_self_test_to_run_and_pass(gates, monkeypatch):
    names = list(gates.SELFTESTS)
    monkeypatch.setattr(gates, "_selftest_names", lambda: names)

    def output(code, lines):
        monkeypatch.setattr(gates, "_selftest", lambda checks, plant=None: subprocess.CompletedProcess(
            checks, code, stdout="".join(f"{ln}\n" for ln in lines), stderr=""))
    passed = [f"PASS {n}: ok" for n in names]
    output(0, passed)
    assert gates.g1_selftest()[0]
    for code, lines in ((1, passed), (1, passed[:-1] + [f"FAIL {names[-1]}: wrong"]), (0, passed[:-1]),
                        (0, passed[1:] + passed[:1])):
        output(code, lines)
        assert not gates.g1_selftest()[0], lines
    # a self-test of ctmcu/selftest.py that the gate does not expect
    names.append("new_check")
    output(0, passed + ["PASS new_check: ok"])
    assert not gates.g1_selftest()[0]


def test_gate_1_needs_each_fault_caught_by_its_check(gates, monkeypatch):
    # the predicted check must fail with a detection message and a nonzero exit, not pass,
    # fail with an error or print its failure and exit with 0
    monkeypatch.setattr(gates, "_selftest_names", lambda: list(gates.SELFTESTS))
    result = {}

    def selftest(checks, plant=None):
        line, code = result.get(plant, (f"FAIL {checks[0]}: caught", 1))
        return subprocess.CompletedProcess(checks, code, stdout=line + "\n", stderr="")
    monkeypatch.setattr(gates, "_selftest", selftest)
    assert gates.g1_planted_faults()[0]
    for line, code in (("PASS controls_verdicts: fine", 0), ("FAIL controls_verdicts: error: KeyError('x')", 1),
                       ("FAIL determinism: caught", 1), ("FAIL controls_verdicts: caught", 0)):
        result = {"P01": (line, code)}
        assert not gates.g1_planted_faults()[0], (line, code)
    result = {}
    monkeypatch.setitem(gates.PLANTED_PREDICTIONS, "P01", "no_such_check")
    assert not gates.g1_planted_faults()[0]


# each planted fault of gate 1 and the self-tests that must catch it, kept here apart from
# scripts/gate_checks.py
PREDICTED = {"P01": ["controls_verdicts"], "P02": ["controls_verdicts"], "P03": ["controls_outputs"],
             "P04": ["controls_outputs"], "P05": ["controls_outputs"], "P06": ["controls_outputs"],
             "P07": ["controls_d2"], "P08": ["controls_d2"], "P09": ["smoke_flags"], "P10": ["controls_verdicts"],
             "P11": ["controls_outputs"], "P12": ["determinism"], "P13": ["literal_pool"], "P17": ["controls_d3"],
             "P18": ["isa_m0plus"], "P19": ["globalisel_fallback_seen"], "P20": ["smoke_flags"],
             "P21": ["undecodable_code"], "P22": ["d3_other_errors"], "P23": ["d3_other_errors"],
             "P24": ["d3_wrong_outputs"], "P25": ["d3_clean_environment"], "P26": ["d3_clean_environment"],
             "P27": ["d3_other_errors"], "P28": ["d3_other_errors"], "P29": ["globalisel_fallback_seen"],
             "P30": ["smoke_flags", "d3_clean_environment"], "P31": ["d3_clean_environment"], "P32": ["isa_m0plus"],
             "P33": ["d3_wrong_outputs"], "P34": ["controls_outputs"]}


def test_gate_1_runs_each_fault_against_its_predicted_checks(gates, monkeypatch):
    # gate 1 plants each fault and runs exactly the self-tests that must catch it, all of them:
    # it fails when P30 does not fail d3_clean_environment, even though it fails smoke_flags
    monkeypatch.setattr(gates, "_selftest_names", lambda: list(gates.SELFTESTS))
    pairs = {(fault, check) for fault, checks in PREDICTED.items() for check in checks}
    ran, missed = [], set()

    def selftest(checks, plant=None):
        ran.append((plant, checks[0]))
        caught = (plant, checks[0]) in pairs - missed
        line = f"FAIL {checks[0]}: caught" if caught else f"PASS {checks[0]}: fine"
        return subprocess.CompletedProcess(checks, 1 if caught else 0, stdout=line + "\n", stderr="")
    monkeypatch.setattr(gates, "_selftest", selftest)
    assert gates.g1_planted_faults()[0] and sorted(ran) == sorted(pairs)
    missed = {("P30", "d3_clean_environment")}
    assert not gates.g1_planted_faults()[0]


# the files that gate 6 requires, as the README and docs/claims.md name them
DOCS = ["README.md", "docs/primer.md", "docs/background.md", "docs/sources.md", "docs/verification-log.md",
        "docs/review.md", "docs/claims.md", "docs/primer-listings.txt", "CITATION.cff", "LICENSE",
        "requirements.lock", "Makefile", ".github/workflows/ci.yml"]
HEADINGS = ["## Main result", "## Quick start", "## Replication", "## Protections and their cost", "## How it works",
            "## Limitations", "## Reproduce everything", "## Repository layout", "## References", "## Licence"]


def test_gate_6_needs_every_document(gates, monkeypatch, tmp_path):
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    for name in DOCS:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("text\n")
    (tmp_path / "CITATION.cff").write_text("orcid: https://orcid.org/0009-0002-5685-7479\n")
    (tmp_path / "LICENSE").write_text("MIT License\n")
    assert gates.g6_docs_present()[0]
    for name in DOCS:
        text = (tmp_path / name).read_text()
        (tmp_path / name).unlink()
        assert not gates.g6_docs_present()[0], name
        (tmp_path / name).write_text(text)
    for name, text in (("CITATION.cff", "orcid: none\n"), ("LICENSE", "Apache License\n")):
        old = (tmp_path / name).read_text()
        (tmp_path / name).write_text(text)
        assert not gates.g6_docs_present()[0], name
        (tmp_path / name).write_text(old)


def test_gate_6_needs_the_parts_of_the_readme(gates, monkeypatch, tmp_path):
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    parts = HEADINGS + ["It contains no timing measurement, no attack and no key recovery.",
                        "![heat map](docs/figures/rq2_heatmap.svg)"]
    readme = tmp_path / "README.md"
    readme.write_text("\n\n".join(parts) + "\n")
    assert gates.g6_readme_structure()[0]
    for part in parts:
        readme.write_text("\n\n".join(x for x in parts if x != part) + "\n")
        assert not gates.g6_readme_structure()[0], part


def test_gate_6_needs_every_readme_key_in_the_claims_table(gates, monkeypatch, tmp_path):
    (tmp_path / "docs").mkdir()
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    (tmp_path / "README.md").write_text("<!--c:rq2_cells-->1<!--/c--> <!--c:rq3_removed_asm_barrier-->2<!--/c--> "
                                        "<!--c:rq1_status_E2-->reproduced<!--/c-->\n")
    claims = tmp_path / "docs" / "claims.md"
    claims.write_text("| 1 | x | Keys `rq2_cells`, `rq3_removed_*`, `rq1_status_<id>` |\n")
    assert gates.g6_claims_table_covers_markers()[0]
    for token in ("`rq2_cells`, ", "`rq3_removed_*`, ", "`rq1_status_<id>`"):
        claims.write_text(claims.read_text().replace(token, ""))
        assert not gates.g6_claims_table_covers_markers()[0], token
        claims.write_text("| 1 | x | Keys `rq2_cells`, `rq3_removed_*`, `rq1_status_<id>` |\n")
    (tmp_path / "README.md").write_text("no claims\n")
    assert not gates.g6_claims_table_covers_markers()[0]


def test_gate_6_needs_every_relative_link_to_resolve(gates, monkeypatch, tmp_path):
    (tmp_path / "docs").mkdir()
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    (tmp_path / "docs" / "a.md").write_text("[back](../README.md#top) [web](https://example.org/x)\n")
    readme = tmp_path / "README.md"
    readme.write_text("[a](docs/a.md) [mail](mailto:x@example.org)\n")
    assert gates.g6_links()[0]
    readme.write_text("[a](docs/a.md) [gone](docs/missing.md)\n")
    assert not gates.g6_links()[0]
    readme.write_text("[a](docs/a.md)\n")
    (tmp_path / "docs" / "a.md").write_text("[gone](missing.md#x)\n")
    assert not gates.g6_links()[0]


def test_gate_6_reads_the_links_of_the_readme_and_of_every_page_of_docs(gates, monkeypatch, tmp_path):
    # also of pages whose names sort before and after those of the repository: a broken link
    # in any one page fails the check and is named
    monkeypatch.setattr(gates, "ROOT", tmp_path)
    (tmp_path / "docs").mkdir()
    pages = ["README.md"] + [f"docs/{n}.md" for n in ("aaa", "background", "claims", "primer", "review", "sources",
                                                      "zzz")]

    def write(broken=None):
        for page in pages:
            good = "README.md" if page == "README.md" else "../README.md"
            (tmp_path / page).write_text(f"[x]({'gone.md' if page == broken else good})\n")
    write()
    assert gates.g6_links() == (True, "broken relative links: none")
    for page in pages:
        write(page)
        assert gates.g6_links() == (False, f"broken relative links: ['{page.split('/')[-1]}: gone.md']"), page


def test_the_runner_logs_every_check_and_fails_on_a_crash(gates, monkeypatch, tmp_path, capsys):
    def fine():
        return True, "fine"

    def crashes():
        raise ValueError("broken")
    log = tmp_path / "verification-log.md"
    monkeypatch.setattr(gates, "LOG", log)
    monkeypatch.setattr(gates, "run", lambda cmd, **kw: subprocess.CompletedProcess(
        cmd, 0, stdout="abc1234\n" if "rev-parse" in cmd else "", stderr=""))
    monkeypatch.setitem(gates.GATES, "9", [fine])
    assert gates.main(["9"]) == 0
    monkeypatch.setitem(gates.GATES, "9", [fine, crashes])
    assert gates.main(["9"]) == 1
    assert gates.main(["no such gate"]) == 2
    text = log.read_text()
    assert text.count("## Gate 9, ") == 2 and "Commit before this run: abc1234. The working tree matched that commit." in text
    assert "- PASS `fine`: fine" in text and "- FAIL `crashes`: error: ValueError('broken')" in text
    assert text.rstrip().endswith("FAIL `crashes`: error: ValueError('broken')")


# the self-tests that CI runs, as the docstring of scripts/ci_check.py names them: those that
# need no compiler other than the system clang 18
CI_SELFTESTS = ["controls_verdicts", "controls_outputs", "controls_d2", "controls_d3", "it_normalisation_needed",
                "isa_m0plus", "m0_model_runs_it", "globalisel_fallback_seen", "undecodable_code", "d3_other_errors",
                "d3_clean_environment", "d3_wrong_outputs"]


def test_the_ci_check_fails_on_each_of_its_parts(monkeypatch):
    # the pins of the system tools, the self-tests that need no other compiler, and the cells
    # of the small matrix, each rebuilt and compared with the committed log, which must hold it
    spec = importlib.util.spec_from_file_location("ci_check", ROOT / "scripts" / "ci_check.py")
    ci = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ci)
    state = {"pins": [], "selftest": 0, "differences": [], "logged": True}
    ran, worked = [], []
    monkeypatch.setattr(ci.toolchains, "pin_problems", lambda names=None: state["pins"])
    monkeypatch.setattr(ci.selftest, "main", lambda names: ran.append(list(names)) or state["selftest"])

    def spec_of(function, profile, compiler, level):
        return {"function": function, "profile": profile, "compiler": compiler, "level": level}
    rq2 = [spec_of("f", "m4", ci.COMPILER, "-O2"), spec_of("f", "m4", ci.COMPILER, "-O3"),
           spec_of("f", "m4", "llvm-15.0.6", "-O2")]
    rq1 = [spec_of("poly_frommsg", "x86_64", ci.COMPILER, "-O2"), spec_of("poly_frommsg", "m4", ci.COMPILER, "-O2"),
           spec_of("poly_frommsg", "x86_64", "llvm-15.0.6", "-O2")]
    monkeypatch.setattr(ci.matrix, "rq2_specs", lambda: rq2)
    monkeypatch.setattr(ci.matrix, "case_specs", lambda: rq1)
    monkeypatch.setattr(ci.matrix, "_work", lambda s: worked.append(s) or {"cell_id": f"{s['function']}-{s['profile']}"})
    monkeypatch.setattr(ci, "committed", lambda path: {"f-m4": {}, "poly_frommsg-x86_64": {}} if state["logged"] else {})
    monkeypatch.setattr(ci.matrix, "record_differences", lambda new, ref: state["differences"])
    assert ci.main() == 0
    assert ran == [CI_SELFTESTS] and worked == [rq2[0], rq1[0]]
    for change in ({"pins": ["ld.lld"]}, {"selftest": 1}, {"differences": ["d1"]}, {"logged": False}):
        state.update(change)
        assert ci.main() == 1, change
        state.update({"pins": [], "selftest": 0, "differences": [], "logged": True})


def test_the_gates_ci_and_the_makefile_write_no_caches():
    # every Python run of the gates passes -B and ruff runs with --no-cache, gate.sh starts
    # the checks with -B, and so do the runs of CI and of make check and make test
    import re
    src = (ROOT / "scripts" / "gate_checks.py").read_text()
    runs = [src[m.end():m.end() + 30] for m in re.finditer(r"\[PY, ", src)]
    assert len(runs) > 10 and all('"-B"' in r for r in runs), runs
    assert '"check", "--no-cache"' in src
    assert 'exec "$PY" -I -B scripts/gate_checks.py' in (ROOT / "scripts" / "gate.sh").read_text()
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text().splitlines()
    pythons = [ln for ln in ci if re.search(r"python3? -|ruff check", ln) and "-m venv" not in ln and "pip install" not in ln]
    assert pythons and all(" -B " in ln or "--no-cache" in ln for ln in pythons), pythons
    make = (ROOT / "Makefile").read_text()
    for target in ("check", "test"):
        recipe = make.split(f"\n{target}:\n", 1)[1].split("\n\n", 1)[0]
        assert recipe.count("\t") == recipe.count(" -B "), (target, recipe)

