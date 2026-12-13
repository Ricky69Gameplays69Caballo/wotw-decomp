SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    TXT_GetString__FUs = 0x8000FFD4;
    func_8000AF7C = 0x8000AF7C;
    func_8000AF6C = 0x8000AF6C;
    func_8000AF74 = 0x8000AF74;
    PSR_SFX_RenderInterfaceFlat = 0x800B44EC;
    TJ_RenderFormattedString__FP24_PSR_FORMATTED_TEXT_DATAffPce = 0x8000B91C;
    . = 0x81080000;
    .text.func_80027F58 : { *(.text.func_80027F58) }
    .text.* : { *(.text.*) }
}
