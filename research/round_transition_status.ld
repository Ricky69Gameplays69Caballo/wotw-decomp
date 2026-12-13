SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    . = 0x81090000;
    .text.func_80028070 : { *(.text.func_80028070) }
    .text.* : { *(.text.*) }
}
