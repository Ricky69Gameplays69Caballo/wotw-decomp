SECTIONS {
  /DISCARD/ : { *(.eh_frame*) }
  . = 0x810C0000;
  .text.DCInvalidateRange : { *(.text.DCInvalidateRange) }
  . = 0x810C0100;
  .text.DCFlushRange : { *(.text.DCFlushRange) }
  . = 0x810C0200;
  .text.func_80089D50 : { *(.text.func_80089D50) }
  . = 0x810C0300;
  .text.func_80089D80 : { *(.text.func_80089D80) }
  . = 0x810C0400;
  .text.func_80089DAC : { *(.text.func_80089DAC) }
  . = 0x810C0500;
  .text.func_80089DD8 : { *(.text.func_80089DD8) }
  . = 0x810C0600;
  .text.func_80089E30 : { *(.text.func_80089E30) }
  . = 0x810C0700;
  .text.cache_range_seed_hid2 : { *(.text.cache_range_seed_hid2) }
}
