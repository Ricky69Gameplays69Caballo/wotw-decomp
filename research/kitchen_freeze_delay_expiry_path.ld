ENTRY(ProcessKitchenFreezeDelayExpiryPath)
SECTIONS {
  . = 0x813A0000;
  .text.ProcessKitchenFreezeDelayExpiryPath : { KEEP(*(.text.ProcessKitchenFreezeDelayExpiryPath)) }
  .text : { *(.text*) }
  g_pGameGlob = 0x801A5B44;
  StartLevelSound__6CAudioi = 0x8007B7F4;
  musunk_FUN_8007c274 = 0x8007C274;
  musunk_FUN_8007c2f0 = 0x8007C2F0;
}
