SECTIONS {
  . = 0x810A0000;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
func_800B6E14 = 0x800B6E14;
