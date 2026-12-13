SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x800C6038;
  .text : { *(.text.func_800C603C) }
}
