SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C9BA4;
  .text : { *(.text.func_800C9BA4) }
}
