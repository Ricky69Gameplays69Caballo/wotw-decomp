ENTRY(func_800CFDB8)
PROVIDE(func_800D0204 = 0x800D0204);
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x81000000;
  .text.func_800CFDB8 : { KEEP(*(.text.func_800CFDB8)) }
}
