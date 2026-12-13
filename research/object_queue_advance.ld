SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    . = 0x81020000;
    .text.func_8000A3E4 : { *(.text.func_8000A3E4) }
}
