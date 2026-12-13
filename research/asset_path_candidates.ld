/* Isolated behavioral test; the original executable remains untouched. */
ENTRY(func_8000C1DC)
SECTIONS {
    . = 0x81000000;
    .text : { *(.text*) }
    .rodata : { *(.rodata*) }
    .data : { *(.data*) }
    .bss : { *(.bss*) }
}
