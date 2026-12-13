SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800BE468;
  .text : { *(.text.func_800BE468) }
}
