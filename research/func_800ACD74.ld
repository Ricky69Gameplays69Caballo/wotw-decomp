SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800ACD74;
  .text : { *(.text.func_800ACD74) }
}
