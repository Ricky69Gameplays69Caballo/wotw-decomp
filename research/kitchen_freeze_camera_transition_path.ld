ENTRY(ProcessKitchenFreezeCameraTransitionPath)
SECTIONS {
  . = 0x81390000;
  .text.ProcessKitchenFreezeCameraTransitionPath : { KEEP(*(.text.ProcessKitchenFreezeCameraTransitionPath)) }
  .text : { *(.text*) }
  g_pGameGlob = 0x801A5B44;
  u8FramesPerSecond = 0x800FC960;
  RemoveControlPoint__7CCameraUc = 0x8002B37C;
}
