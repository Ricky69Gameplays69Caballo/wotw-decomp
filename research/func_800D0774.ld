ENTRY(func_800D0774)
PROVIDE(__cvt_fp2unsigned = 0x8007FF04);
PROVIDE(func_800CDC64 = 0x800CDC64);
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x81000000;
  .text.func_800D0774 : { KEEP(*(.text.func_800D0774)) }
}
