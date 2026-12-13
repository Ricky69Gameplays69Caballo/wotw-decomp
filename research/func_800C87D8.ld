SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C87D8;
  .text : { *(.text.func_800C87D8) }
}
