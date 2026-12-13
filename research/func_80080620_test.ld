SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  func_80080548 = 0x80080548;
  func_8008031C = 0x8008031C;
  . = 0x810C0000;
  .text : { *(.text.func_80080620) *(.text*) }
}
