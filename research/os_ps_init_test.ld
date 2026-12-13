PROVIDE(PPCMfhid2 = 0x8008848C);
PROVIDE(PPCMthid2 = 0x80088494);
PROVIDE(ICFlashInvalidate = 0x80089E0C);
SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x810C0000;
  .text.__OSPSInit : { *(.text.__OSPSInit) }
  . = 0x810C0100;
  .text.ps_init_probe : { *(.text.ps_init_probe) }
  . = 0x810C0200;
  .text.ps_init_seed : { *(.text.ps_init_seed) }
}
