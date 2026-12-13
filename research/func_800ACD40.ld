SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800ACD40;
  .text : { *(.text.func_800ACD40) }
}
