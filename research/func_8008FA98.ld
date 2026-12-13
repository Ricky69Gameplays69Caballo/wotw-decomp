SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x8008FA98;
  .text : { *(.text.func_8008FA98) }
}
