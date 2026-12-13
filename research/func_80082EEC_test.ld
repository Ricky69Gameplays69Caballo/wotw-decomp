SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  func_80082EA0 = 0x80082EA0;
  . = 0x810C0000;
  .text : { *(.text.func_80082EEC) *(.text*) }
}
