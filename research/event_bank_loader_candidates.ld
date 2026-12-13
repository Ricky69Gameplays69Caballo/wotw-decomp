SECTIONS {
  . = 0x810E0000;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
sprintf = 0x800825F8;
strcpy = 0x80082AD4;
func_800BF4C4 = 0x800BF4C4;
func_800BF25C = 0x800BF25C;
func_800BF39C = 0x800BF39C;
func_800BF2B8 = 0x800BF2B8;
func_800BF340 = 0x800BF340;
event_bank_load_worker = 0x800BD1E0;
func_800C23C8 = 0x800C23C8;
func_800C2594 = 0x800C2594;
strlen = 0x80082B58;
func_800C2694 = 0x800C2694;
memset = 0x80082874;
func_800BF4C0 = 0x800BF4C0;
func_800BF4F8 = 0x800BF4F8;
func_800BFEB8 = 0x800BFEB8;
func_800BE468 = 0x800BE468;
