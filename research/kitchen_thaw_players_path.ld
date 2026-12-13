ENTRY(ProcessKitchenUnfreezePlayersPath)
SECTIONS {
  . = 0x81011000;
  .text.ProcessKitchenUnfreezePlayersPath : { KEEP(*(.text.ProcessKitchenUnfreezePlayersPath)) }
  g_pGameGlob = 0x801A5B44;
  UnFreezePlayer__11CPlayerAnim = 0x8003BBE0;
}
