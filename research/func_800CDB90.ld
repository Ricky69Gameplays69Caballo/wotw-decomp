SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800CDB90;
  .text : { *(.text.func_800CDB90) }
}
