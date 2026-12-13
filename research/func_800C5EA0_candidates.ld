ENTRY(func_800C5EA0)
SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  func_800C603C = 0x800C603C;
  func_800811DC = 0x800811DC;
  func_800C03A8 = 0x800C03A8;
  . = 0x81000000;
  .text : { *(.text.func_800C5EA0) }
}
