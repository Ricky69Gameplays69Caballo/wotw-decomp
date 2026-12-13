SECTIONS
{
    .eh_frame 0 : { *(.eh_frame*) }
    . = 0x8000F3DC;
    . = 0x8000FC68;
    .text.APP_LoadTechnicalData__FPc : { *(.text.APP_LoadTechnicalData__FPc) }
    . = 0x8000FFA0;
    .text.APP_LoadAndParseTechnicalData__FUc : { *(.text.APP_LoadAndParseTechnicalData__FUc) }
    . = 0x800808B4;
    .text_func_800808B4 : { *(.text.func_800808B4) }
    . = 0x80082D10;
    .text.func_80082D10 : { *(.text.func_80082D10) }
    . = 0x80082D38;
    .text.func_80082D38 : { *(.text.func_80082D38) }
    . = 0x80085E14;
    .text_func_80085E14 : { *(.text.func_80085E14) }
    . = 0x80088400;
    .text_ppchalt : { *(.text.PPCHalt) }
    . = 0x8008CA34;
    .text_os_unlock_sram : { *(.text.__OSUnlockSram) }
    . = 0x8008CA58;
    .text_os_unlock_sram_ex : { *(.text.__OSUnlockSramEx) }
    . = 0x8008E8CC;
    .text_init_user : { *(.text.__init_user) }
    . = 0x8008E940;
    .text_func_8008E940 : { *(.text.func_8008E940) }
    . = 0x8008E960;
    .text_func_8008E960 : { *(.text.func_8008E960) }
    . = 0x800927EC;
    .text.SIRefreshSamplingRate : { *(.text.SIRefreshSamplingRate) }
    . = 0x800ACD24;
    .text_func_800ACD24 : { *(.text.func_800ACD24) }
    . = 0x800AE230;
    .text : { *(.text.func_800AE230) *(.text.PSR_ReadBAD) }
    . = 0x800AF188;
    .text.CHR_Main_LoadCharacterWithFunction : { *(.text.CHR_Main_LoadCharacterWithFunction) }
    . = 0x800B08EC;
    .text.CHR_CalculateCharacterJoints : { *(.text.CHR_CalculateCharacterJoints) }
    . = 0x800B61C4;
    .text.func_800B61C4 : { *(.text.func_800B61C4) }
    . = 0x800C7180;
    .text.func_800C7180 : { *(.text.func_800C7180) }
    . = 0x800C71AC;
    .text.func_800C71AC : { *(.text.func_800C71AC) }
}
