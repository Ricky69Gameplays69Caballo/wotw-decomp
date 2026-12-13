ENTRY(func_800C4FBC)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  func_800C4E58 = 0x800C4E58;
  func_800C4CF0 = 0x800C4CF0;
  func_800C6C00 = 0x800C6C00;
  . = 0x81000000;
  .text.func_800C4FBC : { KEEP(*(.text.func_800C4FBC)) }
}
