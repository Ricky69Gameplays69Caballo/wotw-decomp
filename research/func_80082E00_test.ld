SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x810C0000;
  .text : { *(.text.func_80082E00) *(.text*) }
}
