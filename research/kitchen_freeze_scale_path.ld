ENTRY(ProcessKitchenFreezeScalePath)
SECTIONS {
  . = 0x81380000;
  .text.ProcessKitchenFreezeScalePath : { KEEP(*(.text.ProcessKitchenFreezeScalePath)) }
  .text : { *(.text*) }
  g_pGameGlob = 0x801A5B44;
}
