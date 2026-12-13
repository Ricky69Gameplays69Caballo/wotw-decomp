SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800CEB58;
  .text : { *(.text.func_800CEB58) }
}
