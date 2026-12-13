ENTRY(func_800B1EC4)
SECTIONS {
  . = 0x81018000;
  .text : {
    *(.text.func_800B1EC4)
    *(.text.func_800B1C78)
    *(.text.func_800B1BE0)
    *(.text*)
  }
  func_800B1AA8 = 0x800B1AA8;
  func_800B1B50 = 0x800B1B50;
  memset = 0x80082874;
  memcpy = 0x800827D0;
}
