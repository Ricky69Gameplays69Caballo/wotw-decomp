SECTIONS {
  . = 0x810E0000;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
func_800C03A8 = 0x800C03A8;
func_800C4C84 = 0x800C4C84;
func_800C5A78 = 0x800C5A78;
