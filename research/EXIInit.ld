SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x80090140;
  .text : { *(.text.EXIInit) }
}
