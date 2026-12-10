/* Controls for RV32IMC and RV64. The same source builds for both. */
    .text

/* ctl_secret_branch(bit, a, b) returns a when bit is not zero, otherwise b.
   It branches on bit, a secret. */
    .global ctl_secret_branch
    .type ctl_secret_branch, @function
ctl_secret_branch:
    beqz a0, 1f
    mv a0, a1
    ret
1:
    mv a0, a2
    ret
    .size ctl_secret_branch, . - ctl_secret_branch

/* ctl_branchless_select(bit, a, b) returns b ^ (-bit & (a ^ b)) with no branch. */
    .global ctl_branchless_select
    .type ctl_branchless_select, @function
ctl_branchless_select:
    neg a0, a0
    xor a1, a1, a2
    and a1, a1, a0
    xor a0, a1, a2
    ret
    .size ctl_branchless_select, . - ctl_branchless_select

/* ctl_public_branch(s, n) returns s ^ 1 when the top bit of n is set, otherwise s ^ 2.
   It branches on n, a public input. On RV64 the 32-bit n arrives sign-extended. */
    .global ctl_public_branch
    .type ctl_public_branch, @function
ctl_public_branch:
    bltz a1, 1f
    xori a0, a0, 2
    ret
1:
    xori a0, a0, 1
    ret
    .size ctl_public_branch, . - ctl_public_branch
