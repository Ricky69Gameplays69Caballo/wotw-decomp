ENTRY(func_800C3EE4)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  func_800C4C84 = 0x800C4C84;
  func_800C03A8 = 0x800C03A8;
  func_800CEC8C = 0x800CEC8C;
  func_800CEC64 = 0x800CEC64;
  func_800CCB28 = 0x800CCB28;
  . = 0x81000000;
  .text.func_800C3EE4 : { KEEP(*(.text.func_800C3EE4)) }
  . = 0x81001000;
  .text.func_800C454C : { *func_800C454C_candidates.o(.text.func_800C454C) }
}
