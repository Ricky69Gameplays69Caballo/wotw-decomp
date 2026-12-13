SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C6274;
  .text : { *(.text.func_800C6274) }
}
