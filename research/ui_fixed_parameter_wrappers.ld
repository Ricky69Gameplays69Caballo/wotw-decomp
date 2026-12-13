SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_800BBDEC = 0x800BBDEC;
    . = 0x810C0000;
    .text : { *(.text.func_800BBE8C) *(.text.func_800BBEB8) *(.text*) }
}
