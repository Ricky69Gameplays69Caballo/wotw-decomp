SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_8001F840 = 0x8001F840;
    func_80010660 = 0x80010660;
    . = 0x8001FC18;
    .text.func_8001FC18 : { *(.text.func_8001FC18) }
}
