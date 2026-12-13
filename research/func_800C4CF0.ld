SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C4CF0;
  .text : { *(.text.func_800C4CF0) }
}
