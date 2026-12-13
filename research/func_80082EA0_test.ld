SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x810C0000;
  .text : { *(.text.func_80082EA0) *(.text*) }
}
