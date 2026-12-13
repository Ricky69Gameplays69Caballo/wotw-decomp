SECTIONS {
  . = 0x810E0000;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
func_800C5634 = 0x800C5634;
func_800C5590 = 0x800C5590;
func_800BFEB8 = 0x800BFEB8;
