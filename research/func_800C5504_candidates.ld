ENTRY(func_800C5504)
SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  func_800C5AEC = 0x800C5AEC;
  func_800C5BB0 = 0x800C5BB0;
  . = 0x81000000;
  .text : { *(.text.func_800C5504) }
}
