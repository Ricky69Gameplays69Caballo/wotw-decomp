ENTRY(func_800B1BE0)
SECTIONS {
  . = 0x81019000;
  .text : { *(.text*) }
  func_800B1AA8 = 0x800B1AA8;
  memcpy = 0x800827D0;
}
