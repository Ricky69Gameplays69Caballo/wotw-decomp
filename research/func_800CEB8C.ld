SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800CEB8C;
  .text : { *(.text.func_800CEB8C) *(.text.func_800CEBF8) }
}
