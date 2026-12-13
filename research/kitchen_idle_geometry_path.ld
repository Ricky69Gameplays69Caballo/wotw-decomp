ENTRY(ProcessKitchenIdleGeometryPath)
SECTIONS {
  . = 0x81350000;
  .text.ProcessKitchenIdleGeometryPath : { KEEP(*(.text.ProcessKitchenIdleGeometryPath)) }
  .text : { *(.text*) }
  g_pGameGlob = 0x801A5B44;
  PSR_ReturnGeometryFromID = 0x800B6CC8;
}
