SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C4CBC;
  .text : { *(.text.func_800C4CBC) }
}
