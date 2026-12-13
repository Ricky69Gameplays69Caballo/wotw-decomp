ENTRY(func_800D00C8)
PROVIDE(OSDisableInterrupts = 0x8008B060);
PROVIDE(OSRestoreInterrupts = 0x8008B088);
PROVIDE(func_800CEAE8 = 0x800CEAE8);
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x81000000;
  .text.func_800D00C8 : { KEEP(*(.text.func_800D00C8)) }
}
