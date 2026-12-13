SECTIONS
{
    . = 0x81400000;
    .text : { *(.text.func_800926E4) *(.text*) }
    .rodata : { *(.rodata*) }
    .data : { *(.data*) }
    .bss : { *(.bss*) *(COMMON) }
}
