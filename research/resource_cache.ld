SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    . = 0x8000A00C;
    .text.func_8000A00C : { *(.text.func_8000A00C) }
}
