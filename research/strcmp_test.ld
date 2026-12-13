SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x810C0000;
  .text : { *(.text.strcmp) *(.text*) }
}
