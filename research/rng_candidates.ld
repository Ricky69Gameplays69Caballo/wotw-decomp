/* Isolated behavioral test, not a replacement for the game's linker script. */
ENTRY(DUN_sgenrand__FUi)
SECTIONS {
    . = 0x81000000;
    .text : { *(.text*) }
    .rodata : { *(.rodata*) }
    .data : { *(.data*) }
    .bss : { *(.bss*) }
}
lbl_80192480 = 0x80192480;
lbl_800FB5C0 = 0x800FB5C0;
lbl_800FB5C4 = 0x800FB5C4;
