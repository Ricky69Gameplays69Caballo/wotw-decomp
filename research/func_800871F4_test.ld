SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x810C0000;
  .text : { *(.text.func_800871F4) *(.text*) }
}
