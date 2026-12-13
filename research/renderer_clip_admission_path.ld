SECTIONS {
  . = 0x81070000;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
func_800BC4E4 = 0x800BC4E4;
