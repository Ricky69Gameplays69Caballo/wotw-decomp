SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_800C6FF0 = 0x800C6FF0;
    func_800C6FC8 = 0x800C6FC8;
    . = 0x81030000;
    .text.func_8000A09C : { *(.text.func_8000A09C) }
}
