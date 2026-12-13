SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  OSReport = 0x8008A9B4;
  . = 0x810C0000;
  .text : { *(.text.func_800B9E08) *(.text*) }
}
