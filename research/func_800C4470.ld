SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C4470;
  .text : { *(.text.func_800C4470) }
}
