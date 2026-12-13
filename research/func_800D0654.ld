ENTRY(func_800D0654)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x81000000;
  .text : { KEEP(*(.text.func_800D0654)) }
}
