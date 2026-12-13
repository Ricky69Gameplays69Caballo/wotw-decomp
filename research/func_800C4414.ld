ENTRY(func_800C4414)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  func_800CFDF8 = 0x800CFDF8;
  . = 0x81000000;
  .text : { KEEP(*(.text.func_800C4414)) }
}
