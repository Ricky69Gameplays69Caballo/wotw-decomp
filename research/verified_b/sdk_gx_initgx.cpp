// Dolphin SDK GXInit.c __GXInitGX (0x800A99AC): puts the whole GX state machine into its documented defaults by
// calling the public setters -- render mode picked from the boot TV format (NTSC / PAL / MPAL / EURGB60 tables at
// 0x80187540 / 0x8018793C / 0x80187798 / 0x80187AE0), copy clear, texgens, vertex arrays and formats, identity
// matrices, viewport / scissor, channels, the default texture, TEV orders / ops / swap tables, indirect stages, fog,
// blend / z / dither, the EFB copy settings, the pixel-engine pokes, and finally the GP perf metrics.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define SDAF(off) (*(volatile float *)(0x802613A0u - (off)))
#define GX SDA(0x68F8)
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
int func_80098AA0(void);                                          // VIGetTvFormat
void func_800A660C(uint32_t *clr, uint32_t z);                    // GXSetCopyClear
void func_800A530C(int dst, int func, int src, int mtx, int norm, int pt);   // GXSetTexCoordGen2
void func_800A558C(int n);                                        // GXSetNumTexGens
void func_800A4A40(void);                                         // GXClearVtxDesc
void func_800A52FC(void);                                         // GXInvalidateVtxCache
void func_800A5270(int attr, uint32_t base, int stride);          // GXSetArray
void func_800A4CD4(int fmt, uint32_t list);                       // GXSetVtxAttrFmtv
void func_800A5ECC(int width, int fmt);                           // GXSetLineWidth
void func_800A5F0C(int size, int fmt);                            // GXSetPointSize
void func_800A5F4C(int coord, int line, int point);               // GXEnableTexOffsets
void func_800A8BA0(float *m, int id);                             // GXLoadPosMtxImm
void func_800A8BF0(float *m, int id);                             // GXLoadNrmMtxImm
void func_800A8C40(int id);                                       // GXSetCurrentMtx
void func_800A8C74(float *m, int id, int type);                   // GXLoadTexMtxImm
void func_800A8DB8(float x, float y, float w, float h, float n, float f);   // GXSetViewport
void func_800A8B14(uint32_t p);                                   // GXSetProjectionv
void func_800A5FD8(int en);                                       // GXSetCoPlanar
void func_800A5F94(int mode);                                     // GXSetCullMode
void func_800A8EB8(int mode);                                     // GXSetClipMode
void func_800A8E00(uint32_t l, uint32_t t, uint32_t w, uint32_t h);   // GXSetScissor
void func_800A8E78(int x, int y);                                 // GXSetScissorBoxOffset
void func_800A6FD4(int n);                                        // GXSetNumChans
void func_800A7010(int chan, int en, int amb, int mat, int lights, int diff, int attn);   // GXSetChanCtrl
void func_800A6DF4(int chan, uint32_t *c);                        // GXSetChanAmbColor
void func_800A6EE4(int chan, uint32_t *c);                        // GXSetChanMatColor
void func_800A7B34(void);                                         // GXInvalidateTexAll
void func_800A7B7C(uint32_t cb);                                  // GXSetTexRegionCallback
void func_800A7B90(uint32_t cb);                                  // GXSetTlutRegionCallback
void func_800A7350(uint8_t *obj, uint32_t img, int w, int h, int fmt, int ws, int wt, int mip);   // GXInitTexObj
void func_800A78E4(uint8_t *obj, int map);                        // GXLoadTexObj
void func_800A88AC(int stage, int coord, int map, int color);     // GXSetTevOrder
void func_800A8A48(int n);                                        // GXSetNumTevStages
void func_800A8388(int stage, int mode);                          // GXSetTevOp
void func_800A87DC(int c0, int r0, int op, int c1, int r1);       // GXSetAlphaCompare
void func_800A8820(int op, int fmt, int bias);                    // GXSetZTexture
void func_800A865C(int stage, int sel);                           // GXSetTevKColorSel
void func_800A86B8(int stage, int sel);                           // GXSetTevKAlphaSel
void func_800A8714(int stage, int ras, int tex);                  // GXSetTevSwapMode
void func_800A875C(int id, int r, int g, int b, int a);           // GXSetTevSwapModeTable
void func_800A82E8(int stage);                                    // GXSetTevDirect
void func_800A82C4(int n);                                        // GXSetNumIndStages
void func_800A8180(int stage, int s, int t);                      // GXSetIndTexCoordScale
void func_800AA2E4(int type, uint32_t *c, float s, float e, float n, float f);   // GXSetFog
void func_800AA508(int en, int center, uint32_t table);           // GXSetFogRangeAdj
void func_800AA62C(int type, int src, int dst, int op);           // GXSetBlendMode
void func_800AA680(int en);                                       // GXSetColorUpdate
void func_800AA6AC(int en);                                       // GXSetAlphaUpdate
void func_800AA6D8(int en, int func, int upd);                    // GXSetZMode
void func_800AA70C(int before);                                   // GXSetZCompLoc
void func_800AA814(int en);                                       // GXSetDither
void func_800AA840(int en, int a);                                // GXSetDstAlpha
void func_800AA740(int pix, int z);                               // GXSetPixelFmt
void func_800AA87C(int odd, int even);                            // GXSetFieldMask
void func_800AA8B4(int field, int half);                          // GXSetFieldMode
void func_800A6030(uint32_t l, uint32_t t, uint32_t w, uint32_t h);   // GXSetDispCopySrc
void func_800A6128(uint32_t w, uint32_t h);                       // GXSetDispCopyDst
void func_800A6540(float s);                                      // GXSetDispCopyYScale
void func_800A62B0(int clamp);                                    // GXSetCopyClamp
void func_800A6684(int aa, uint32_t pattern, int vf, uint32_t vfilter);   // GXSetCopyFilter
void func_800A688C(int gamma);                                    // GXSetDispCopyGamma
void func_800A628C(int en);                                       // GXSetDispCopyFrame2Field
void func_800A6B94(void);                                         // GXClearBoundingBox
void func_800A5A38(int en);                                       // GXPokeColorUpdate
void func_800A59BC(int en);                                       // GXPokeAlphaUpdate
void func_800A5A74(int en);                                       // GXPokeDither
void func_800A59D4(int type, int src, int dst, int op);           // GXPokeBlendMode
void func_800A5988(int func, int thr);                            // GXPokeAlphaMode
void func_800A599C(int mode);                                     // GXPokeAlphaRead
void func_800A5A50(int en, int a);                                // GXPokeDstAlpha
void func_800A5A8C(int en, int func, int upd);                    // GXPokeZMode
void func_800AA92C(uint32_t perf0, uint32_t perf1);               // GXSetGPMetric
void func_800AB31C(void);                                         // GXClearGPMetric

void func_800A99AC(void) {   // __GXInitGX
    uint32_t black = SDA(0x68EC), white = SDA(0x68E8), clear = SDA(0x68E4);
    uint32_t rm;
    switch (func_80098AA0()) {
    case 0: rm = 0x80187540u; break;
    case 1: rm = 0x8018793Cu; break;
    case 5: rm = 0x80187AE0u; break;
    case 2: rm = 0x80187798u; break;
    default: rm = 0x80187540u; break;
    }
    uint32_t c = black;
    func_800A660C(&c, 0x00FFFFFF);
    for (int i = 0; i < 8; i++)
        func_800A530C(i, 1, 4 + i, 0x3C, 0, 0x7D);
    func_800A558C(1);
    func_800A4A40();
    func_800A52FC();
    for (int i = 9; i <= 0x18; i++)
        func_800A5270(i, GX, 0);
    for (int i = 0; i < 8; i++)
        func_800A4CD4(i, 0x80188000u);
    func_800A5ECC(6, 0);
    func_800A5F0C(6, 0);
    for (int i = 0; i < 8; i++)
        func_800A5F4C(i, 0, 0);
    float one = SDAF(0x68E0), zero = SDAF(0x68F0);
    float m[12] = {one, zero, zero, zero, zero, one, zero, zero, zero, zero, one, zero};
    func_800A8BA0(m, 0);
    func_800A8BF0(m, 0);
    func_800A8C40(0);
    func_800A8C74(m, 0x3C, 0);
    func_800A8C74(m, 0x7D, 0);
    float z = SDAF(0x68F0);
    func_800A8DB8(z, z, (float)H(rm + 4), (float)H(rm + 8), z, SDAF(0x68E0));
    func_800A8B14(0x801880D0u);
    func_800A5FD8(0);
    func_800A5F94(2);
    func_800A8EB8(0);
    func_800A8E00(0, 0, H(rm + 4), H(rm + 6));
    func_800A8E78(0, 0);
    func_800A6FD4(0);
    func_800A7010(4, 0, 0, 1, 0, 0, 2);
    uint32_t a1 = white;
    func_800A6DF4(4, &a1);
    uint32_t m1 = clear;
    func_800A6EE4(4, &m1);
    func_800A7010(5, 0, 0, 1, 0, 0, 2);
    uint32_t a2 = white;
    func_800A6DF4(5, &a2);
    uint32_t m2 = clear;
    func_800A6EE4(5, &m2);
    func_800A7B34();
    func_800A7B7C(0x800A8F64u);
    func_800A7B90(0x800A9060u);
    uint8_t tex[0x20];
    func_800A7350(tex, 0x80187FE0u, 4, 4, 3, 0, 0, 0);
    for (int i = 0; i < 8; i++)
        func_800A78E4(tex, i);
    for (int i = 0; i < 8; i++)
        func_800A88AC(i, i, i, 4);
    for (int i = 8; i < 16; i++)
        func_800A88AC(i, 0xFF, 0xFF, 0xFF);
    func_800A8A48(1);
    func_800A8388(0, 3);
    func_800A87DC(7, 0, 0, 7, 0);
    func_800A8820(0, 0x11, 0);
    for (int i = 0; i < 16; i++) {
        func_800A865C(i, 6);
        func_800A86B8(i, 0);
        func_800A8714(i, 0, 0);
    }
    func_800A875C(0, 0, 1, 2, 3);
    func_800A875C(1, 0, 0, 0, 3);
    func_800A875C(2, 1, 1, 1, 3);
    func_800A875C(3, 2, 2, 2, 3);
    for (int i = 0; i < 16; i++)
        func_800A82E8(i);
    func_800A82C4(0);
    func_800A8180(0, 0, 0);
    func_800A8180(1, 0, 0);
    func_800A8180(2, 0, 0);
    func_800A8180(3, 0, 0);
    uint32_t fc = white;
    float f1v = SDAF(0x68E0);
    func_800AA2E4(0, &fc, SDAF(0x68F0), f1v, SDAF(0x68DC), f1v);
    func_800AA508(0, 0, 0);
    func_800AA62C(0, 4, 5, 0);
    func_800AA680(1);
    func_800AA6AC(1);
    func_800AA6D8(1, 3, 1);
    func_800AA70C(1);
    func_800AA814(1);
    func_800AA840(0, 0);
    func_800AA740(0, 0);
    func_800AA87C(1, 1);
    int half = H(rm + 0x10) == (uint32_t)H(rm + 8) * 2 ? 1 : 0;
    func_800AA8B4(B(rm + 0x18), half);
    func_800A6030(0, 0, H(rm + 4), H(rm + 6));
    func_800A6128(H(rm + 4), H(rm + 6));
    func_800A6540((float)H(rm + 8) / (float)H(rm + 6));
    func_800A62B0(3);
    func_800A6684(B(rm + 0x19), rm + 0x1A, 1, rm + 0x32);
    func_800A688C(0);
    func_800A628C(0);
    func_800A6B94();
    func_800A5A38(1);
    func_800A59BC(1);
    func_800A5A74(0);
    func_800A59D4(0, 0, 1, 0xF);
    func_800A5988(7, 0);
    func_800A599C(1);
    func_800A5A50(0, 0);
    func_800A5A8C(1, 7, 1);
    func_800AA92C(0x23, 0x16);
    func_800AB31C();
}
}
