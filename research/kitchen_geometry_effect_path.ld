ENTRY(ProcessKitchenGeometryEffectPath)
SECTIONS {
  . = 0x813C0000;
  .text.ProcessKitchenGeometryEffectPath : { KEEP(*(.text.ProcessKitchenGeometryEffectPath)) }
  .text : { *(.text*) }
  func_800B1B00 = 0x800B1B00;
  func_800B1EC4 = 0x800B1EC4;
  func_8004DFCC = 0x8004DFCC;
}
