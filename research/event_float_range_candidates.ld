SECTIONS {
  . = 0x810E0000;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
func_800BFEB8 = 0x800BFEB8;
