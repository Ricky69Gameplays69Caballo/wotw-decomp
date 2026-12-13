ENTRY(func_800C5AEC)
SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  func_800C0E60 = 0x800C0E60;
  func_800C5A8C = 0x800C5A8C;
  . = 0x81000000;
  .text : { *(.text.func_800C5AEC) }
}
