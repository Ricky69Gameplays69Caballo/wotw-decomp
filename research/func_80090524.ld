SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x80090524;
  .text : { *(.text.func_80090524) }
}
