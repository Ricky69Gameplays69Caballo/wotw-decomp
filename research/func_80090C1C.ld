SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x80090C1C;
  .text : { *(.text.func_80090C1C) }
}
