SECTIONS {
  . = 0x810D0000;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
OSReport = 0x8008A9B4;
PPCHalt = 0x80088400;
