SECTIONS
{
  /DISCARD/ : { *(.eh_frame*) *(.debug*) *(.comment*) }
  .text.func_8008F8D8 0x8008F8D8 : { *(.text.func_8008F8D8) }
  .text.EXIProbe 0x80091000 : { *(.text.EXIProbe) }
}
