ENTRY(ProcessKitchenIdleGeometryDispatchPath)
SECTIONS {
  . = 0x813D0000;
  .text.ProcessKitchenIdleGeometryDispatchPath : { KEEP(*(.text.ProcessKitchenIdleGeometryDispatchPath)) }
  .text : { *(.text*) }
  g_pGameGlob = 0x801A5B44;
  ResetTextures__10CKitchenSEb = 0x8006E650;
  PSR_ReturnGeometryFromID = 0x800B6CC8;
  RandomGeometryOffset__Fv = 0x80004B70;
}
