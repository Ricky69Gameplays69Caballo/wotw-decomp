ENTRY(func_800C454C)
SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  func_800CEC8C = 0x800CEC8C;
  func_800CEC64 = 0x800CEC64;
  func_800CCB28 = 0x800CCB28;
  . = 0x81000000;
  .text.func_800C454C : { KEEP(*(.text.func_800C454C)) }
}
