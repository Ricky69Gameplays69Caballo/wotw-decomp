SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C0DAC;
  .text : { *(.text.func_800C0DAC) }
}
