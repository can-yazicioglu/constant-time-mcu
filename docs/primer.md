# Primer: constant-time code, compilers and the detectors

This page explains the idea behind the repository on one small function. Sources are labelled S1 to S11 and listed in [sources.md](sources.md). Statements about this repository point to its files.

## 1. Why a branch on a secret matters

On a Cortex-M0+, a conditional branch takes two cycles when it is taken and one cycle when it is not (S7, Table 3.1). If a program branches on a bit of a key, its running time can therefore depend on that bit. Cryptographic code avoids this by a programming discipline usually called constant-time: no branch and no memory address may depend on a secret (the properties that S1 measures, Section 3), and no instruction with a variable running time may take a secret operand (S2 also checks these, Section 3.1). The four papers this repository builds on study how compiled code keeps these rules (S1 to S4, summarised in [background.md](background.md)).

Instead of `if (bit) r = a; else r = b;`, constant-time code computes a mask and selects with bitwise operations. This is the first function of the corpus ([a01_sel_and_or.c](../corpus/tierA/a01_sel_and_or.c)). It mirrors the select of S1 Figure 1(b) and `constant_time_select_w` of BoringSSL without its value barrier. The mask is all ones when bit 0 of `bit` is 1 and all zeros when it is 0:

```c
uint32_t ct_sel_and_or(uint32_t bit, uint32_t a, uint32_t b)
{
    uint32_t mask = CTM_BARRIER32(-(bit & 1u));
    return (a & mask) | (b & ~mask);
}
```

In the plain variant `CTM_BARRIER32(x)` is just `x` ([ctm.h](../corpus/ctm.h)). The source has no branch.

## 2. Why a compiler may put a branch back

An optimising compiler is free to replace this arithmetic by any code with the same result. LLVM recognises the mask pattern and turns it into its `select` instruction, which means "pick a or b depending on a condition" (S1 Section 7, S3 Section IV-A). The backend for each target then decides how to implement the `select`:

- x86-64 has a conditional move instruction, `cmov`, which the x86 cmov conversion of S3 (Section IV-A) works on. The Cortex-M4 and the Cortex-M33 have the IT instruction (S8 Table 3-1, S9), which makes up to four following instructions conditional (S9, section on IT).
- ARMv6-M, the architecture of the Cortex-M0+, has no IT instruction (S7). The base RISC-V instruction set has no conditional move or select. The Zicond extension adds two instructions for this, but the RV32IMC profile used here does not include it (S10).
- On targets without such instructions, a `select` that survives to instruction selection can become a branch. S4 describes this for its Finalize ISel pass, which turns pseudo conditional moves into conditional branches on targets without conditional moves such as RISC-V (Section 7.2), and reports that RISC-V lowers selects to branches more often for this reason (Section 8.2). Other passes can also turn a select into a branch, among them SelectOptimize and CodeGenPrepare (S4 Section 7.2, Table 4) and, on x86-64, the cmov conversion, which turns conditional move instructions back into branches (S3 Sections II-C and IV-A).

Whether a branch appears also depends on the compiler version. In RQ2 the number of levels at which this function branches, for clang 15.0.6, 17.0.6, 18.1.3 and 23.1.7 in that order, is <!--c:rq2_row_ct_sel_and_or_m0plus-->0 0 5 5<!--/c--> on the Cortex-M0+ and <!--c:rq2_row_ct_sel_and_or_rv32imc-->5 0 5 5<!--/c--> on RV32IMC, of five levels ([rq2.md](results/rq2.md)). A `select` alone does not decide it: with clang 15.0.6 at `-O2` the last IR before instruction selection (printed with `-mllvm -print-after-all`) still holds `select i1 %5, i32 0, i32 %1`, and the Cortex-M0+ backend turns it into a mask with `rsbs` and `ands`, without a branch.

## 3. The worked example

The same source, built by clang 23.1.7 at `-O2` for three profiles with the flags of a matrix cell. The listings below are shortened from [primer-listings.txt](primer-listings.txt), which `scripts/primer_listing.py` writes:

```
== m0plus (Cortex-M0+)
   10000:  lsls  r0, r0, #0x1f
   10002:  beq   0x10006
   10004:  mov   r2, r1
   10006:  mov   r0, r2
   10008:  bx    lr

== m4 (Cortex-M4)
   10000:  lsls  r0, r0, #0x1f
   10002:  it    eq
   10004:  moveq r1, r2
   10006:  mov   r0, r1
   10008:  bx    lr

== rv32imc
   10000:  andi  a0, a0, 0x1
   10002:  beqz  a0, 0x10006
   10004:  mv    a2, a1
   10006:  mv    a0, a2
   10008:  ret
```

On the Cortex-M0+, `lsls` shifts bit 0 of `bit` into the top bit and sets the zero flag when bit 0 is 0. Then `beq` jumps over `mov r2, r1` exactly when bit 0 is 0. With bit 0 set the processor also executes `mov r2, r1`, with bit 0 clear it skips it. The RV32IMC code has the same shape with `beqz`.

By the cycle counts of S7 Table 3.1 (zero wait states), both Cortex-M0+ paths take six cycles: `lsls` 1, `beq` 1 when not taken and 2 when taken, each `mov` 1 and `bx` 2. This example therefore shows a difference in control flow, which is what the detectors look for, and not a difference in time.

On the Cortex-M4, `it eq` makes the next instruction conditional. `moveq r1, r2` changes `r1` only when the zero flag is set, and the instructions follow each other in the same order whatever the value of `bit`.

What the detectors report for these three cells (from `results/cells.jsonl`):

| Profile | D1 verdict | Executed instructions | First divergence |
|---|---|---|---|
| Cortex-M0+ | <!--c:primer_d1_m0plus-->violation<!--/c--> | <!--c:primer_insns_m0plus-->4 or 5<!--/c--> | after <!--c:primer_branch_m0plus-->0x10002<!--/c-->, next <!--c:primer_next_m0plus-->0x10006 and 0x10004<!--/c--> |
| Cortex-M4 | <!--c:primer_d1_m4-->clean<!--/c--> | <!--c:primer_insns_m4-->5<!--/c--> | none |
| RV32IMC | <!--c:primer_d1_rv32imc-->violation<!--/c--> | <!--c:primer_insns_rv32imc-->4 or 5<!--/c--> | after <!--c:primer_branch_rv32imc-->0x10002<!--/c-->, next <!--c:primer_next_rv32imc-->0x10006 and 0x10004<!--/c--> |

## 4. How the detectors decide

**D1, dynamic ([emulate.py](../ctmcu/emulate.py)).** The linked function is loaded into the Unicorn emulator for its profile and called under the target's calling convention. Public arguments keep one fixed value. Secret arguments take structured extremes (all zero, all one and boundary values, alternating bit patterns for buffers), twelve random values from a seed that depends only on the function name, each followed by a copy with one bit flipped in one secret (for a secret with a restricted range, a value drawn again from its range, which can equal the first), three runs in which the two secrets of each declared pair are equal (`equal_pairs` in [functions.py](../ctmcu/functions.py), for example the two buffers of `ct_verify`) and, for a secret with at most 64 possible values, every value ([inputs.py](../ctmcu/inputs.py)). That gives <!--c:runs_min-->27<!--/c--> to <!--c:runs_max-->54<!--/c--> runs per cell of the three matrices. Each run records the address of every executed instruction. If two runs give different address sequences, the cell is a violation, and the first point where they part is stored. Every run also compares the function's outputs with a reference written in Python ([functions.py](../ctmcu/functions.py)) and checks that the function left its input buffers unchanged, so a harness that runs the wrong code fails.

Two details matter for the Cortex-M profiles. The Cortex-M0+ profile runs on the Unicorn model of the Cortex-M0, as Unicorn has no Cortex-M0+ model, and the other two on the models of their cores. Outside its M-class mode Unicorn builds the model that D1 asks for, which D1 checks, and in that mode Unicorn 2.1.4 builds its Cortex-M33 model whatever Cortex-M model is asked for, so the profiles leave that mode out. And Unicorn does not report an instruction inside an IT block whose condition fails, although the instruction is still part of the block. D1 puts such instructions back into the trace (`normalise` in emulate.py). The self-test `it_normalisation_needed` shows that without this step the IT select of [arm_it.S](../controls/arm_it.S), a control written in assembly, would look like a violation.

**D2, static ([static.py](../ctmcu/static.py)).** The function is disassembled with Capstone. D2 marks IT blocks and the instructions they make conditional, and lists as candidates conditional branches, indirect jumps, calls and tail calls. An instruction inside an IT block that writes the program counter, such as `popeq {r4, pc}`, counts as a conditional branch (S9 lists these instructions in its section on IT). The two detectors check each other in every cell: when D1 reports a violation, the instruction where the traces part must be a candidate, or be a conditional or indirect branch inside a function that the cell reaches through the listed calls, and when D2 lists no candidate, D1 must be clean. On the Cortex-M0+ profile D2 also flags any instruction that ARMv6-M does not have, and on RV32IMC any atomic, floating point or Zicond instruction, in the function and in every function that it reaches through calls. Such an instruction makes the cell invalid. The check is needed because Unicorn's Cortex-M0 model executes IT, CBZ and CBNZ without a fault (self-tests `m0_model_runs_it` and `isa_m0plus`, unit test `test_each_arm_profile_runs_on_the_model_of_its_core`). Capstone 5 does not decode the Zicond instructions at all, so D2 also requires every code byte of these functions to be decoded, and a byte it could not decode makes the cell invalid as well (self-test `undecodable_code`).

**D3, native, x86-64 only ([native.py](../ctmcu/native.py)).** The function runs natively under Valgrind's Memcheck, with the secret marked as undefined through the client request `VALGRIND_MAKE_MEM_UNDEFINED`. Memcheck then reports "Conditional jump or move depends on uninitialised value(s)" when a jump depends on the secret (S11, section 4.2.2). It also checks definedness when a value forms a memory address (S11, section 4.5.1). The x86-64 controls show the report for such a value, "Use of uninitialised value of size N", for a load from an address chosen by the secret (`ctl_secret_load`), which D1 and D2 do not see, and for the target of an indirect jump (`ctl_secret_indirect_jump`). A conditional move on the secret gives no report with Valgrind 3.22.0, as the x86-64 control `ctl_cmov_select` shows. S11 names a move only in the text of the message for a conditional jump and does not say when a conditional move is reported. It says that most low-level operations, such as adds, compute the definedness of their result from that of their operands without a report (section 4.5.1). D3 reads Memcheck's errors as XML and sorts them by kind. A Memcheck error of any other kind, such as an invalid read, makes the cell invalid, also when the cell has a report. So do a fatal signal, an exit status that does not match the errors and native outputs that differ from the expected ones (self-tests `d3_other_errors` and `d3_wrong_outputs`). After a report Valgrind exits with 99 whatever the status of the program, so there an early exit shows as missing outputs. D3 checks D1 on the replicated case.

## 5. What a verdict means

A violation means that two runs with different secrets made the processor take different paths through the function. A clean verdict means that no pair of runs did. It is evidence for these inputs, not a proof for all inputs. D1 and D2 look at control flow only. D3 would also see a secret used as a memory address, but it runs on x86-64 only. None of them looks at instruction latency, caches or power.
