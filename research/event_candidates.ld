/* Isolated behavioral test. The original executable remains untouched. */
ENTRY(__13CEventManager)
SECTIONS {
    . = 0x81000000;
    .text : { *(.text*) }
    .rodata : { *(.rodata*) }
    .data : { *(.data*) }
    .bss : { *(.bss*) }
}
