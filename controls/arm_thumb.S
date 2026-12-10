/* Controls for the Arm M-profile targets. Only ARMv6-M (Thumb-1) instructions are
   used, so the same object runs on Cortex-M0+, Cortex-M4 and Cortex-M33. */
    .syntax unified
    .thumb
    .text

/* ctl_secret_branch(bit, a, b) returns a when bit is not zero, otherwise b.
   It branches on bit, a secret. */
    .global ctl_secret_branch
    .type ctl_secret_branch, %function
    .thumb_func
ctl_secret_branch:
    cmp r0, #0
    beq 1f
    movs r0, r1
    bx lr
1:
    movs r0, r2
    bx lr
    .size ctl_secret_branch, . - ctl_secret_branch

/* ctl_branchless_select(bit, a, b) returns b ^ (-bit & (a ^ b)) with no branch. */
    .global ctl_branchless_select
    .type ctl_branchless_select, %function
    .thumb_func
ctl_branchless_select:
    rsbs r0, r0, #0
    eors r1, r2
    ands r1, r0
    eors r1, r2
    movs r0, r1
    bx lr
    .size ctl_branchless_select, . - ctl_branchless_select

/* ctl_public_branch(s, n) returns s ^ 1 when the top bit of n is set, otherwise s ^ 2.
   It branches on n, a public input. The top bit is used so that a harness which
   wrongly varied n would make this control diverge in about half of the runs. */
    .global ctl_public_branch
    .type ctl_public_branch, %function
    .thumb_func
ctl_public_branch:
    cmp r1, #0
    blt 1f
    movs r2, #2
    eors r0, r2
    bx lr
1:
    movs r2, #1
    eors r0, r2
    bx lr
    .size ctl_public_branch, . - ctl_public_branch
