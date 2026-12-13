SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800ACDA4;
  .text : { *(.text.func_800ACDA4) }
}
