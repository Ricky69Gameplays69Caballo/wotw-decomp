SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  func_8008A9B4 = 0x8008A9B4;
  func_80080824 = 0x80080824;
  func_80080D8C = 0x80080D8C;
  . = 0x810C0000;
  .text : { *(.text.func_8007D298) *(.text*) }
}
