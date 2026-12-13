ENTRY(ProcessKitchenFreezeDispatchPath)
SECTIONS {
  . = 0x813B0000;
  .text.ProcessKitchenFreezeDispatchPath : { KEEP(*(.text.ProcessKitchenFreezeDispatchPath)) }
  .text : { *(.text*) }
  g_pGameGlob = 0x801A5B44;
  u8FramesPerSecond = 0x800FC960;
  RemoveControlPoint__7CCameraUc = 0x8002B37C;
}
