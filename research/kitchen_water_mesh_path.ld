ENTRY(ProcessKitchenWaterMeshPath)
SECTIONS {
  . = 0x81012000;
  .text.ProcessKitchenWaterMeshPath : { KEEP(*(.text.ProcessKitchenWaterMeshPath)) }
  func_800B1B00 = 0x800B1B00;
  func_800B1EC4 = 0x800B1EC4;
}
