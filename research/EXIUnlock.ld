SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x80090408;
  .text : { *(.text.EXIUnlock) }
}
