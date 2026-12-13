SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_800C6F80 = 0x800C6F80;
    . = 0x81050000;
    .text.func_8000A154 : { *(.text.func_8000A154) }
}
