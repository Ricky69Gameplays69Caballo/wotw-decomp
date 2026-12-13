SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x8008F620;
  .text : { *(.text.func_8008F620) }
}
