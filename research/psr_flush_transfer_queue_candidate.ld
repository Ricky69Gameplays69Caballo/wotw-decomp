ENTRY(func_800B19B8)
SECTIONS {
  . = 0x81016000;
  .text : { *(.text*) }
  PpcMemcpy = 0x800827D0;
  func_80089D50 = 0x80089D50;
  func_80089DAC = 0x80089DAC;
}
