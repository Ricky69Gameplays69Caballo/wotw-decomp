SECTIONS {
  . = 0x81050000;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
func_800B9E08 = 0x800B9E08;
func_800B9E80 = 0x800B9E80;
func_800B2468 = 0x800B2468;
func_80082874 = 0x80082874;
