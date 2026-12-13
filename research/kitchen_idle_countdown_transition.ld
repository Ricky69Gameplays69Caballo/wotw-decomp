ENTRY(ProcessKitchenIdleCountdownTransitionPath)
SECTIONS {
  . = 0x81360000;
  .text.ProcessKitchenIdleCountdownTransitionPath : { KEEP(*(.text.ProcessKitchenIdleCountdownTransitionPath)) }
  .text : { *(.text*) }
  g_pGameGlob = 0x801A5B44;
  TIME_GetElapsedGameTime__Fv = 0x80029FF0;
  AddControlPoint__7CCameraP5Vec3FT1b = 0x8002B2E8;
  StartLevelSound__6CAudioi = 0x8007B7F4;
  musunk_FUN_8007c2f0 = 0x8007C2F0;
}
