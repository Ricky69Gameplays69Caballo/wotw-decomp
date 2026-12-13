SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C60C0;
  .text : { *(.text.func_800C60C0) }
}
