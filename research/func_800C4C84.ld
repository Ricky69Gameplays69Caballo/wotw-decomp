SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C4C84;
  .text : { *(.text.func_800C4C84) }
}
