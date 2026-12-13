SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_80012B50 = 0x80012B50;
    func_80012434 = 0x80012434;
    func_800127E8 = 0x800127E8;
    func_80010E74 = 0x80010E74;
    func_8001084C = 0x8001084C;
    func_8001083C = 0x8001083C;
    func_80011E6C = 0x80011E6C;
    func_80010700 = 0x80010700;
    func_8001034C = 0x8001034C;
    func_80011420 = 0x80011420;
    . = 0x810C0000;
    .text.func_80028274 : { *(.text.func_80028274) }
    .text.* : { *(.text.*) }
}
