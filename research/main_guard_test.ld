SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x810C0000;
  .text.__main : { *(.text.__main) }
  . = 0x810C0100;
  .text.record : { *(.text.record_constructor) }
  . = 0x810C0200;
  .text.stubs : { *(.text.ctor_stub_*) }
  PROVIDE(func_80086B28 = 0x80086B28);
}
