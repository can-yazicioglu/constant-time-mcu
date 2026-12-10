/* One linker script for every profile. Code and read-only data at 0x00010000,
   writable data at 0x20000000. Unwind tables and notes are not needed. */
SECTIONS
{
  . = 0x00010000;
  .text : { *(.text .text.*) }
  .rodata : { *(.rodata .rodata.* .srodata .srodata.*) }
  . = 0x20000000;
  .data : { *(.data .data.* .sdata .sdata.*) }
  .bss : { *(.bss .bss.* .sbss .sbss.* COMMON) }
  /DISCARD/ : { *(.ARM.exidx* .ARM.extab* .eh_frame* .comment .note* .riscv.attributes .ARM.attributes) }
}
