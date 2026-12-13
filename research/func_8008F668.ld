SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x8008F668;
  .text : { *(.text.func_8008F668) }
}
