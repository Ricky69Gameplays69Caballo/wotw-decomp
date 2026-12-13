// PSR shadow texture copy (0x800BA20C). With shadows enabled (0x8018896C) it copies the EFB (screen size from
// 0x800B65EC) into the shadow buffer (0x801F7D60) as an I8-style texture, then builds the records that sample it:
// the texture (0x801F7CD0: image, the 32-byte texture object template from 0x801F7D40, cleared tail), its layer
// (0x801F7CFC: texture, no TLUT -1), an empty texture-matrix pair (0x801F7D38) and a cleared material
// (0x801F7D08, one stage, layer and matrices linked) published at 0x80188974; registers it (0x800B5644) and restores
// the default render state.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SHADOW_BUF W(0x801F7D60u)
#define TEX 0x801F7CD0u
#define LAYER 0x801F7CFCu
#define MATERIAL 0x801F7D08u
#define TEXMTX 0x801F7D38u

extern "C" {
uint8_t *func_800B65EC(void);
void func_800A60AC(int x, int y, int w, int h);                 // GXSetTexCopySrc
void func_800A615C(int w, int h, int fmt, int mipmap);          // GXSetTexCopyDst
void func_800A6A08(void *dst, int clear);                       // GXCopyTex
void func_800A5964(void);
void func_800A7B34(void);
void *func_80082874(void *p, int c, uint32_t n);                // memset
void func_800B5644(void);
void func_800A558C(int a);
uint32_t func_800B82F8(void);
void func_800A8388(int a, uint32_t b);
void func_800AA6D8(int a, int b, int c);                        // GXSetZMode
}

extern "C" void func_800BA20C(void) {
    if (W(0x8018896Cu) == 0)
        return;
    uint32_t w = H(func_800B65EC() + 4);
    func_800A60AC(0, 0, w, H(func_800B65EC() + 6));
    w = H(func_800B65EC() + 4);
    func_800A615C(w, H(func_800B65EC() + 6), 6, 0);
    func_800A6A08((void *)SHADOW_BUF, 0);
    func_800A5964();
    func_800A7B34();
    W(TEX) = SHADOW_BUF;
    W(TEX + 0x28) = 0;
    for (int k = 0; k < 0x20; k += 4)
        W(TEX + 4 + k) = W(0x801F7D40u + k);
    W(LAYER) = TEX;
    W(LAYER + 8) = 0xFFFFFFFF;
    W(TEXMTX) = 0;
    W(TEXMTX + 4) = 0;
    B(TEX + 0x24) = 0;
    B(TEX + 0x25) = 0;
    B(TEX + 0x26) = 0;
    B(TEX + 0x27) = 0;
    W(LAYER + 4) = 0;
    func_80082874((void *)MATERIAL, 0, 0x30);
    W(MATERIAL + 4) = 1;
    W(0x80188974u) = MATERIAL;
    W(MATERIAL + 0x20) = LAYER;
    W(MATERIAL + 0x10) = TEXMTX;
    func_800B5644();
    func_800A558C(1);
    func_800A8388(0, func_800B82F8());
    func_800AA6D8(1, 3, 1);
}
