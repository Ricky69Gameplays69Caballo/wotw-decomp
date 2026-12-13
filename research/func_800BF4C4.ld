SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800BF4C4;
  .text : { *(.text.func_800BF4C4) }
}
