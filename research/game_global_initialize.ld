SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_8000916C = 0x8000916C;
    func_800E481C = 0x800E481C;
    func_80047E2C = 0x80047E2C;
    func_800C6F38 = 0x800C6F38;
    func_800062B0 = 0x800062B0;
    func_80007540 = 0x80007540;
    func_8001009C = 0x8001009C;
    func_800144BC = 0x800144BC;
    __5CFade = 0x80009D54;
    func_8007A92C = 0x8007A92C;
    func_80055614 = 0x80055614;
    func_8005F33C = 0x8005F33C;
    func_8000A074 = 0x8000A074;
    __13CEventManager = 0x800034A0;
    . = 0x810B0000;
    .text.func_800292E8 : { *(.text.func_800292E8) }
    .text.* : { *(.text.*) }
}
