SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    func_8000650C = 0x8000650C;
    StartFeSound__6CAudioi = 0x8007AAAC;
    func_80027ED0 = 0x80027ED0;
    . = 0x81070000;
    .text.func_80027E1C : { *(.text.func_80027E1C) }
    .text.* : { *(.text.*) }
}
