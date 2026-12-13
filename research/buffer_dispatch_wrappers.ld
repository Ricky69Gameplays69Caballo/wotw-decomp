SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_800CCDA0 = 0x800CCDA0;
    func_800CCDF4 = 0x800CCDF4;
    . = 0x810C0000;
    .text : { *(.text.func_800C22B8) *(.text.func_800C22E4) *(.text*) }
}
