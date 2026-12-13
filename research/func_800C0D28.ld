SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x81000000;
  .text.func_800C0D28 : { *(.text.func_800C0D28) }
  . = 0x81000080;
  .text.func_800C0D58 : { *(.text.func_800C0D58) }
}
