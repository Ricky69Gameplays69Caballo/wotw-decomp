SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C6C00;
  .text : { *(.text.func_800C6C00) }
}
