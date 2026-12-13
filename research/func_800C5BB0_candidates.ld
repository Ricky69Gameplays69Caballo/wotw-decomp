ENTRY(func_800C5BB0)
SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  func_800C0EBC = 0x800C0EBC;
  sqrt = 0x800810E4;
  func_800C603C = 0x800C603C;
  func_800811DC = 0x800811DC;
  func_800C03A8 = 0x800C03A8;
  func_800C5A54 = 0x800C5A54;
  func_800C5AEC = 0x800C5AEC;
  . = 0x81000000;
  .text.c5bb0 : { *(.text.func_800C5BB0) }
  . = 0x81001000;
  .text.c5ea0 : { *(.text.func_800C5EA0) }
}
