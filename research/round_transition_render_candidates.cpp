typedef unsigned int u32;
typedef float f32;

extern "C" char *TXT_GetString__FUs(unsigned short id);
extern "C" void func_8000AF7C(void *ui, int *layout);
extern "C" void func_8000AF6C(void *ui, short enabled);
extern "C" void func_8000AF74(void *ui, f32 alpha);
extern "C" void PSR_SFX_RenderInterfaceFlat(void *sfx, void *texture,
                                                void *rect, f32 x, f32 width,
                                                f32 y, f32 height);
extern "C" void TJ_RenderFormattedString__FP24_PSR_FORMATTED_TEXT_DATAffPce(
    void *text, f32 x, f32 y, const char *format, ...);

extern "C" void func_80027F58() {
    u32 rect[4];
    volatile u32 *layout = (volatile u32 *)0x800F25F4;
    rect[0] = layout[0];
    rect[1] = layout[1];
    rect[2] = layout[2];
    rect[3] = layout[3];

    const char *first = TXT_GetString__FUs(0xE0);
    const char *second = TXT_GetString__FUs(0xE1);
    u32 game = *(volatile u32 *)0x801A5B44;
    void *ui = *(void **)(game + 0x514);
    func_8000AF7C(ui, (int *)0x80173E48);
    func_8000AF6C(ui, 1);
    func_8000AF74(ui, *(volatile f32 *)0x800F2604);

    PSR_SFX_RenderInterfaceFlat(0, 0, rect,
        *(volatile f32 *)0x800F2608, *(volatile f32 *)0x800F2608,
        *(volatile f32 *)0x800F260C, *(volatile f32 *)0x800F260C);

    void *text = (void *)((u32)ui + 0x91C);
    TJ_RenderFormattedString__FP24_PSR_FORMATTED_TEXT_DATAffPce(
        text, *(volatile f32 *)0x800F2610, *(volatile f32 *)0x800F2614, first);
    TJ_RenderFormattedString__FP24_PSR_FORMATTED_TEXT_DATAffPce(
        text, *(volatile f32 *)0x800F2610, *(volatile f32 *)0x800F2618, second);
}
