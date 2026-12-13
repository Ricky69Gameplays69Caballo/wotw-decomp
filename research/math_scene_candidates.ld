SECTIONS {
  . = 0x81040000;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
func_8009E36C = 0x8009E36C;
func_800A087C = 0x800A087C;
