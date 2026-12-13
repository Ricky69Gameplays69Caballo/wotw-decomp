SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C4F84;
  .text : { *(.text.func_800C4F84) }
}
