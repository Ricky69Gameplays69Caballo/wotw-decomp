SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C6EA4;
  .text : { *(.text.func_800C6EA4) }
}
