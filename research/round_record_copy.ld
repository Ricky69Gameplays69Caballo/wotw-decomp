SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    . = 0x80029E1C;
    .text.func_80029E1C : { *(.text.func_80029E1C) }
}
