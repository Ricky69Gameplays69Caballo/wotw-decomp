SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C70D0;
  .text : { *(.text.func_800C70D0) }
}
