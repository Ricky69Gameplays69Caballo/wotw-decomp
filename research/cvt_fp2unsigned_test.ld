SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x810D0000;
  .text.__cvt_fp2unsigned : { *(.text.__cvt_fp2unsigned) }
}
