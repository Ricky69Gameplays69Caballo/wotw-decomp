SECTIONS {
  . = 0x810B0000;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
func_800B6E14 = 0x800B6E14;
