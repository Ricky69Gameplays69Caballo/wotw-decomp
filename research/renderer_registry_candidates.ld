SECTIONS {
  . = 0x81060000;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
func_800B8B68 = 0x800B8B68;
