SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x8008EAF0;
  .text : { *(.text.func_8008EAF0) }
}
