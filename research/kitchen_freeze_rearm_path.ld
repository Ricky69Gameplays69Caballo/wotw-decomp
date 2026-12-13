ENTRY(ProcessKitchenFreezeRearmPath)
SECTIONS {
  . = 0x813A0000;
  .text.ProcessKitchenFreezeRearmPath : { KEEP(*(.text.ProcessKitchenFreezeRearmPath)) }
  .text : { *(.text*) }
  u8FramesPerSecond = 0x800FC960;
  TIME_GetElapsedGameTime__Fv = 0x80029FF0;
  BoundedRandom__FUlUl = 0x80004C18;
}
