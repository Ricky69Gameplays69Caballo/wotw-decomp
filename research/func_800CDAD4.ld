SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800CDAD4;
  .text : { *(.text.func_800CDAD4) }
}
