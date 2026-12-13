ENTRY(func_800D04FC)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x81000000;
  .text : { KEEP(*(.text.func_800D04FC)) }
}
