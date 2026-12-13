SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x8008FC80;
  .text : { *(.text.EXIDeselect) }
}
