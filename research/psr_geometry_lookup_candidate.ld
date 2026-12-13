ENTRY(PSR_ReturnGeometryFromID)
SECTIONS {
  . = 0x81015000;
  .text : { *(.text*) }
  func_80082BC4 = 0x80082BC4;
  OSReport = 0x8008A9B4;
}
