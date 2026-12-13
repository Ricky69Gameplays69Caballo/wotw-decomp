SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x810C0000;
  .text.func_80086BF0 : { *(.text.func_80086BF0) }
  . = 0x810C0100;
  .text.func_80086C30 : { *(.text.func_80086C30) }
}
