SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_800143B4 = 0x800143B4;
    . = 0x810A0000;
    .text.func_800292C8 : { *(.text.func_800292C8) }
    .text.* : { *(.text.*) }
}
