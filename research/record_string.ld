SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    . = 0x800A0F1C;
    .text.func_800A0F1C : { *(.text.func_800A0F1C) }
}
