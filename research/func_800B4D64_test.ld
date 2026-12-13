SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  func_800B4A48 = 0x800B4A48;
  func_800AA6D8 = 0x800AA6D8;
  func_800BBD28 = 0x800BBD28;
  . = 0x810C0000;
  .text : { *(.text.func_800B4D64) *(.text*) }
}
