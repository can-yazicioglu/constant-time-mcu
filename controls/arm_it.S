/* Extra controls for Cortex-M4 and Cortex-M33 only (ARMv7-M and later have IT).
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

/* ctl_it_return(bit, a, b) also returns a when bit is not zero, otherwise b, but it
   returns early from inside an IT block when bit is not zero (bxne lr), so the
   instruction sequence depends on bit. */
    .global ctl_it_return
    .type ctl_it_return, %function
    .thumb_func
ctl_it_return:
    mov r3, r0
    mov r0, r1
    cmp r3, #0
    it ne
    bxne lr
    mov r0, r2
    bx lr
    .size ctl_it_return, . - ctl_it_return
