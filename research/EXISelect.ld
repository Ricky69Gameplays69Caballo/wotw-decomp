SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x8008FB54;
  .text : { *(.text.EXISelect) }
}
