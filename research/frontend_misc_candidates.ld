SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x810EE000;
  .text : { *(.text .text.*) }
  .rodata : { *(.rodata .rodata.*) }
  .data : { *(.data .data.*) }
  .bss : { *(.bss .bss.*) *(COMMON) }
}
