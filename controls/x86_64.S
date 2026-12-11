/* Controls for x86-64 (System V calling convention). */
    .intel_syntax noprefix
    .text

/* ctl_secret_branch(bit, a, b) returns a when bit is not zero, otherwise b.
   It branches on bit, a secret. */
    .globl ctl_secret_branch
    .type ctl_secret_branch, @function
ctl_secret_branch:
    test edi, edi
    je 1f
    mov eax, esi
    ret
1:
    mov eax, edx
    ret
    .size ctl_secret_branch, . - ctl_secret_branch

/* ctl_branchless_select(bit, a, b) returns b ^ (-bit & (a ^ b)) with no branch. */
    .globl ctl_branchless_select
    .type ctl_branchless_select, @function
ctl_branchless_select:
    mov eax, edi
    neg eax
    xor esi, edx
    and esi, eax
    xor esi, edx
    mov eax, esi
    ret
    .size ctl_branchless_select, . - ctl_branchless_select

/* ctl_public_branch(s, n) returns s ^ 1 when the top bit of n is set, otherwise s ^ 2.
   It branches on n, a public input. */
    .globl ctl_public_branch
    .type ctl_public_branch, @function
ctl_public_branch:
    mov eax, edi
    test esi, esi
    js 1f
    xor eax, 2
    ret
1:
    xor eax, 1
    ret
    .size ctl_public_branch, . - ctl_public_branch

/* ctl_cmov_select(bit, a, b) returns a when bit is not zero, otherwise b, with a
   conditional move and no branch. The executed instructions do not depend on bit, and
   memcheck 3.22.0 gives no report for the conditional move. S11 names a move only in
   the text of its message for a conditional jump and does not say when one is reported. */
    .globl ctl_cmov_select
    .type ctl_cmov_select, @function
ctl_cmov_select:
    mov eax, edx
    test edi, edi
    cmovne eax, esi
    ret
    .size ctl_cmov_select, . - ctl_cmov_select

/* ctl_secret_indirect_jump(bit, a, b) returns a when bit is not zero, otherwise b. It
   chooses the jump target with a conditional move on bit and jumps through a register,
   so the executed instructions depend on bit, and Memcheck reports the target as a use
   of an uninitialised value. */
    .globl ctl_secret_indirect_jump
    .type ctl_secret_indirect_jump, @function
ctl_secret_indirect_jump:
    lea rcx, [rip + 1f]
    lea r8, [rip + 2f]
    test edi, edi
    cmovne rcx, r8
    jmp rcx
1:
    mov eax, edx
    ret
2:
    mov eax, esi
    ret
    .size ctl_secret_indirect_jump, . - ctl_secret_indirect_jump

/* ctl_secret_load(bit, a, b) returns a when bit is 1 and b when bit is 0. It stores b and
   a in the red zone below the stack pointer and loads the one at the index bit, so the
   address depends on bit while the executed instructions do not. D1 sees no difference,
   and Memcheck reports the address as a use of an uninitialised value. */
    .globl ctl_secret_load
    .type ctl_secret_load, @function
ctl_secret_load:
    mov dword ptr [rsp - 8], edx
    mov dword ptr [rsp - 4], esi
    and edi, 1
    mov eax, dword ptr [rsp + rdi*4 - 8]
    ret
    .size ctl_secret_load, . - ctl_secret_load
    .section .note.GNU-stack,"",@progbits
