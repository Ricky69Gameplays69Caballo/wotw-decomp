ENTRY(func_800D08F8)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x81000000;
  .text.func_800D08F8 : { KEEP(*(.text.func_800D08F8)) }
}
