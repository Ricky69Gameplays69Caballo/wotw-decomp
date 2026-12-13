SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_800143B4 = 0x800143B4;
    func_80027F58 = 0x80027F58;
    . = 0x81010000;
    .text.func_80027F18 : { *(.text.func_80027F18) }
}
