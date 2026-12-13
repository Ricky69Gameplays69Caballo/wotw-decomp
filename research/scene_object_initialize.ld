SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_80014460 = 0x80014460;
    func_8001083C = 0x8001083C;
    func_80012AD0 = 0x80012AD0;
    func_80012AC0 = 0x80012AC0;
    func_80011420 = 0x80011420;
    . = 0x810C0000;
    .text.func_80028078 : { *(.text.func_80028078) }
    .text.* : { *(.text.*) }
}
