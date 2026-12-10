/* Extra control for Cortex-M4 and Cortex-M33 only (ARMv7-M and later have IT).
   ctl_it_select(bit, a, b) returns a when bit is not zero, otherwise b, through an
   IT block. On hardware both predicated instructions are fetched and the one that
   fails its condition behaves as a no-op, so the instruction sequence does not
   depend on bit. */
    .syntax unified
    .thumb
    .text
    .global ctl_it_select
    .type ctl_it_select, %function
    .thumb_func
ctl_it_select:
    cmp r0, #0
    ite ne
    movne r0, r1
    moveq r0, r2
    bx lr
    .size ctl_it_select, . - ctl_it_select
