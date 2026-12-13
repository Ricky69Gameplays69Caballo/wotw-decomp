SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x80090A60;
  .text : { *(.text.func_80090A60) }
}
