ENTRY(func_800C4E58)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  func_800C03A8 = 0x800C03A8;
  func_800C44A8 = 0x800C44A8;
  . = 0x81000000;
  .text.func_800C4E58 : { KEEP(*(.text.func_800C4E58)) }
  . = 0x81001000;
  .text.func_800C5480 : { KEEP(*(.text.func_800C5480)) }
  . = 0x81002000;
  .text : { *(.text) }
}
