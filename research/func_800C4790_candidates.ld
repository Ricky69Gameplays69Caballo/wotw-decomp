ENTRY(func_800C4790)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  func_800C0460 = 0x800C0460;
  func_800C03A8 = 0x800C03A8;
  func_800C44A8 = 0x800C44A8;
  OSDisableInterrupts = 0x8008B060;
  OSRestoreInterrupts = 0x8008B088;
  . = 0x81000000;
  .text.func_800CCC90 : { KEEP(*(.text.func_800CCC90)) }
  . = 0x81001000;
  .text.func_800C4790 : { KEEP(*(.text.func_800C4790)) }
  . = 0x81002000;
  .text.func_800CCA64 : { KEEP(*(.text.func_800CCA64)) }
  . = 0x81003000;
  .text.func_800CCE48 : { KEEP(*(.text.func_800CCE48)) }
  . = 0x81004000;
  .text.func_800C4D5C : { KEEP(*(.text.func_800C4D5C)) }
  . = 0x81005000;
  .text.ccb84 : { *func_800CCB84_candidates.o(.text) }
  . = 0x81006000;
  .text.func_800C4FBC : { KEEP(*(.text.func_800C4FBC)) }
  . = 0x81007000;
  .text.func_800C4E58 : { KEEP(*(.text.func_800C4E58)) }
  . = 0x81008000;
  .text.cf0 : { *func_800C4CF0_candidates.o(.text) }
  . = 0x81009000;
  .text.func_800C6C00 : { KEEP(*(.text.func_800C6C00)) }
  . = 0x8100A000;
  .text.c51cc : { *func_800C51CC_candidates.o(.text) }
  . = 0x8100B000;
  .text.func_800C5480 : { KEEP(*(.text.func_800C5480)) }
}
