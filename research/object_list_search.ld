SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_80082908 = 0x80082908;
    . = 0x81040000;
    .text.func_8000A28C : { *(.text.func_8000A28C) }
    . = 0x81040100;
    .text.func_8000A338 : { *(.text.func_8000A338) }
    . = 0x81040200;
    .text.func_8000A1FC : { *(.text.func_8000A1FC) }
    .text.* : { *(.text.*) }
}
