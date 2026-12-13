SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C7110;
  .text : { *(.text.func_800C7110) }
}
