SECTIONS
{
    /DISCARD/ : { *(.eh_frame*) }
    OSDisableInterrupts = 0x8008B060;
    OSRestoreInterrupts = 0x8008B088;
    . = 0x8009E374;
    .text.func_8009E374 : { *(.text.func_8009E374) }
    . = 0x8009E4C8;
    .text.func_8009E4C8 : { *(.text.func_8009E4C8) }
    . = 0x8009E3AC;
    .text.__CARDGetControlBlock : { *(.text.__CARDGetControlBlock) }
    . = 0x8009E464;
    .text.__CARDPutControlBlock : { *(.text.__CARDPutControlBlock) }
    . = 0x8009E4F8;
    .text.CARDFreeBlocks : { *(.text.CARDFreeBlocks) }
    . = 0x8009E71C;
    .text.func_8009E71C : { *(.text.func_8009E71C) }
    . = 0x8009EB20;
    .text.func_8009EB20 : { *(.text.func_8009EB20) }
}
