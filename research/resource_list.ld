SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    . = 0x8000A488;
    .text.func_8000A488 : { *(.text.func_8000A488) }
}
