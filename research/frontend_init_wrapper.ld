SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_800ACD24 = 0x800ACD24;
    . = 0x800C7ED0;
    .text_func_800C7ED0 : { *(.text.func_800C7ED0) }
    . = 0x81400000;
    .text_func_800AD234 : { *(.text.func_800AD234) }
    .text : { *(.text.func_800CA01C) }
    .rodata : { *(.rodata*) }
    .data : { *(.data*) }
    .bss : { *(.bss*) *(COMMON) }
}
