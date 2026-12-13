SECTIONS
{
    .eh_frame 0 : { *(.eh_frame*) }
    . = 0x800AEC20;
    .text.func_800AEC20 : { *(.text.func_800AEC20) }
    . = 0x800B10A4;
    .text.func_800B10A4 : { *(.text.func_800B10A4) }
    . = 0x800B88DC;
    .text.PSR_StartViewport : { *(.text.PSR_StartViewport) }
    . = 0x800B8B14;
    .text.PSR_BeginRenderList : { *(.text.PSR_BeginRenderList) }
    . = 0x800B9B84;
    .text.func_800B9B84 : { *(.text.func_800B9B84) }
    . = 0x800B9C94;
    .text.PSR_VSync : { *(.text.PSR_VSync) }
    . = 0x800B9D1C;
    .text.func_800B9D1C : { *(.text.func_800B9D1C) }
    . = 0x800BAE58;
    .text : { *(.text.func_800BAE58) }
}
