SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C5384;
  .text : { *(.text.func_800C5384) }
}
