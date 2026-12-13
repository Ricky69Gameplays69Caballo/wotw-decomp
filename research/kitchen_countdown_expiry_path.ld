ENTRY(ProcessKitchenCountdownExpiryPath)
SECTIONS {
  . = 0x81370000;
  .text.ProcessKitchenCountdownExpiryPath : { KEEP(*(.text.ProcessKitchenCountdownExpiryPath)) }
  .text : { *(.text*) }
  g_pGameGlob = 0x801A5B44;
  CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv = 0x8004DFCC;
  StopEvent__6CAudioPv = 0x8007B9D4;
  StartLevelSound__6CAudioi = 0x8007B7F4;
  musunk_FUN_8007c2f0 = 0x8007C2F0;
}
