SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    APP_Malloc__FUiUiUi = 0x8000F3B8;
    func_800897C8 = 0x800897C8;
    memset = 0x80082874;
    . = 0x8000F31C;
    .text.APP_Malloc__FUiUi : { *(.text.APP_Malloc__FUiUi) }
    . = 0x8000F418;
    .text.func_8000F418 : { *(.text.func_8000F418) }
    . = 0x8000F468;
    .text.APP_TempMalloc__FUiUi : { *(.text.APP_TempMalloc__FUiUi) }
    . = 0x8000F4C8;
    .text.func_8000F4C8 : { *(.text.func_8000F4C8) }
}
