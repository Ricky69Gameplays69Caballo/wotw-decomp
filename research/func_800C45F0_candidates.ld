ENTRY(func_800C45F0)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  func_800C4FBC = 0x800C4FBC;
  func_800C0460 = 0x800C0460;
  func_800C03A8 = 0x800C03A8;
  func_800C44A8 = 0x800C44A8;
  OSDisableInterrupts = 0x8008B060;
  OSRestoreInterrupts = 0x8008B088;
  . = 0x81000000;
  .text.func_800C45F0 : { KEEP(*(.text.func_800C45F0)) }
  . = 0x81001000;
  .text.func_800C4D5C : { *func_800C4D5C_candidates.o(.text.func_800C4D5C) }
  . = 0x81002000;
  .text.ccb84 : { *func_800CCB84_candidates.o(.text) }
  . = 0x81003000;
  .text.func_800CCC90 : { *func_800CCC90_candidates.o(.text.func_800CCC90) }
  . = 0x81004000;
  .text.func_800CCA64 : { *func_800CCA64_candidates.o(.text.func_800CCA64) }
  . = 0x81005000;
  .text.func_800CCE48 : { *func_800CCE48_candidates.o(.text.func_800CCE48) }
}
