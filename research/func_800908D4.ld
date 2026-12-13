SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800908D4;
  .text : { *(.text.func_800908D4) }
}
