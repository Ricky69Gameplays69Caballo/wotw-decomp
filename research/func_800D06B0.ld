ENTRY(func_800D06B0)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x81000000;
  .text.func_800D06B0 : { KEEP(*(.text.func_800D06B0)) }
  . = 0x81001000;
  .text.__cvt_fp2unsigned : { KEEP(*cvt_fp2unsigned_candidates.o(.text.__cvt_fp2unsigned)) }
}
