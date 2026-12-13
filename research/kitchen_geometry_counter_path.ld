ENTRY(ProcessKitchenGeometryCounterPath)
SECTIONS
{
  . = 0x81013000;
  .text : { *(.text.ProcessKitchenGeometryCounterPath) *(.text*) }
  func_800B1B00 = 0x800B1B00;
  func_800B1EC4 = 0x800B1EC4;
  /DISCARD/ : { *(.comment) *(.eh_frame) *(.note*) }
}
