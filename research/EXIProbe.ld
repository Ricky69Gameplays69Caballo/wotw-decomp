SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x8008F858;
  .text : { *(.text.EXIProbe) }
}
