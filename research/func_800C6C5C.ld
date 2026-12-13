SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C6C5C;
  .text : { *(.text.func_800C6C5C) }
}
