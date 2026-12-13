SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_8001FD74 = 0x8001FD74;
    func_8001FE7C = 0x8001FE7C;
    func_80020130 = 0x80020130;
    func_80020978 = 0x80020978;
    func_8001FB50 = 0x8001FB50;
    func_8001FC18 = 0x8001FC18;
    . = 0x81060000;
    .text.func_8001FACC : { *(.text.func_8001FACC) }
}
