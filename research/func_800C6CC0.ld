SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C6CC0;
  .text : { *(.text.func_800C6CC0) *(.text.notify) }
}
