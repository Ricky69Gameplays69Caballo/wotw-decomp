SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C6E38;
  .text : { *(.text.func_800C6E38) }
}
