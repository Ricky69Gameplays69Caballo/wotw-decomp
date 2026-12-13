SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800904E4;
  .text : { *(.text.func_800904E4) }
}
