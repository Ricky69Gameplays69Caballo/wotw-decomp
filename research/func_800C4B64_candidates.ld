ENTRY(func_800C4B64)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  func_800D0144 = 0x800D0144;
  func_800D01B4 = 0x800D01B4;
  func_800D01C8 = 0x800D01C8;
  func_800D01DC = 0x800D01DC;
  func_800D01F0 = 0x800D01F0;
  func_800D04EC = 0x800D04EC;
  . = 0x81000000;
  .text.func_800C4B10 : { KEEP(*(.text.func_800C4B10)) }
  . = 0x81001000;
  .text.func_800C4B64 : { KEEP(*(.text.func_800C4B64)) }
}
