SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800CA08C;
  .text : { *(.text.func_800CA08C) }
}
