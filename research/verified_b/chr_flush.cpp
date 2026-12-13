// CHR draw-list flush for one render bucket (0x800B8F04, func_800B8F04) and the GX draw-sync callback (0x800B9AA4).
// Buckets: 0 opaque, 1 alpha-tested, 2 / 3 shadow and its overlay pass, 4 translucent, 5 additive. The flush sets the bucket's
// render state, precomputes each entry's camera-space position matrix, loads matrices in batches of up to ten slots, and for
// every material texture record selects vertex descriptors, arrays and textures before calling the display list (or the
// skinned submit for characters).
#include <stdint.h>
extern "C" {

void func_800AA680(uint32_t enable);                                   // GXSetZCompLoc-style toggle
void func_800AA6AC(uint32_t enable);                                   // GXSetAlphaUpdate
void func_800AA70C(uint32_t enable);                                   // GXSetDstAlpha-like
void func_800A87DC(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e);   // GXSetAlphaCompare
void func_800A7010(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f, uint32_t g);   // GXSetChanCtrl
void func_800AA62C(uint32_t a, uint32_t b, uint32_t c, uint32_t d);   // GXSetBlendMode
void func_800A5F94(uint32_t mode);                                     // GXSetCullMode
void func_800A85E8(uint32_t chan, void *color);                        // GXSetChanMatColor
void func_800A8504(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f);   // GXSetTevOrder-like
void func_800A8458(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e);   // GXSetTevColorIn
int func_800B6E08(void);                                               // mirrored view
void func_800AA6D8(uint32_t a, uint32_t b, uint32_t c);                // GXSetZMode
void func_800A8BA0(float *mtx, uint32_t id);                           // GXLoadPosMtxImm
void func_80092928(const float *src, float *inv);                      // PSMTXInverse
void func_800A8BF0(float *mtx, uint32_t id);                           // GXLoadNrmMtxImm
void func_800A8C40(uint32_t id);                                       // GXSetCurrentMtx
void func_800BBCE8(void);                                              // fog on
void func_800A8EB8(uint32_t enable);                                   // GXSetColorUpdate-like
void func_800B5F40(uint8_t *entry);                                    // per-entry lighting
void func_800B5DBC(void *lights, uint8_t *texRec);                     // per-material lighting
void func_800AEB34(uint8_t *draw);                                     // skinned matrices
void func_800A4A40(void);                                              // GXClearVtxDesc
void func_800A4424(void *desc);                                        // GXSetVtxDescv
void func_800A5270(uint32_t attr, void *base, uint32_t stride);        // GXSetArray
void func_800B3FCC(void *tex);                                         // untextured mode
void func_800A7970(void *tlut, uint32_t id);                           // GXLoadTlut
void func_800A78E4(void *obj, uint32_t map);                           // GXLoadTexObj
void func_800B5FF4(void);                                              // two-texture TEV
void func_800B10D0(uint8_t *draw, uint8_t *texRec, float scale);       // skinned submit
void func_800D14E4(void *list, uint32_t size);                         // GXCallDisplayList
void func_800B5F94(void);                                              // single-texture TEV
void func_800BBD28(void);                                              // fog off
void func_800BC68C(uint8_t *entry, uint32_t a, uint32_t b, uint32_t c, uint32_t d);   // debug bounds
void func_800A88AC(uint32_t a, uint32_t b, uint32_t c, uint32_t d);   // GXSetTevOp-like
void func_800BBCE4(uint32_t token);                                    // token handler
void func_800A4A40(void);

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define B(p, off) (*(uint8_t *)((uint8_t *)(p) + (off)))
#define F(p, off) (*(float *)((uint8_t *)(p) + (off)))

#define gBucketCount ((uint32_t *)0x80188810u)
#define gCullFront (*(uint32_t *)0x80188804u)
#define gCullBack (*(uint32_t *)0x80188808u)
#define gShadowOff (*(uint32_t *)0x80188800u)
#define gShadowColor (*(uint32_t *)0x80188870u)
#define gCurrentEntry (*(uint8_t **)0x8018886Cu)
#define gDebugBounds (*(uint32_t *)0x801887FCu)
#define gView ((const float *)0x801F7A8Cu)
#define gDrawSyncCb (*(void (**)(uint32_t))0x801F7A6Cu)

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

void func_800B8F04(int mode) {
    uint8_t L[0x118] __attribute__((aligned(8)));      // L[x] mirrors r1 + x of the original frame
    uint8_t stride;
    uint8_t *start, *end, *p;
    uint32_t cull, cullDraw;
    int depthPass;                                      // shadow buckets: no lighting / textures from the material
    int alphaTest;                                      // bucket 1
    uint32_t zfunc, zupdate, blendOn;
    uint8_t *cached;
    int32_t loaded, batchBase;

    W(L, 0xF0) = W(0x800F80ACu, 0);
    W(L, 0xF4) = W(0x800F80ACu, 4);
    W(L, 0xA0) = W(0x8018882Cu, 0);
    W(L, 0xB4) = W(0x80188838u, 0);
    W(L, 0xA4) = W(0x801F7BCCu, 0);
    W(L, 0xAC) = W(0x80188834u, 0);
    W(L, 0xB0) = W(0x80188830u, 0);
    W(L, 0xA8) = W(0x80188834u, 0);
    W(L, 0x88) = W(L, 0xA0);
    W(L, 0x8C) = W(L, 0xA4);
    W(L, 0x90) = W(L, 0xA8);
    W(L, 0x94) = W(L, 0xAC);
    W(L, 0x98) = W(L, 0xB0);
    W(L, 0x9C) = W(L, 0xB4);
    W(L, 0xA0) = W(0x800F80B4u, 0);                    // per-bucket entry strides (6 bytes)
    H(L, 0xA4) = H(0x800F80B4u, 4);
    if (mode == 3) gBucketCount[3] = gBucketCount[2];

    stride = B(L, 0xA0 + mode);
    start = (uint8_t *)W(L, 0x88 + mode * 4);
    cull = gCullFront;
    end = start + gBucketCount[mode] * stride;
    depthPass = (uint32_t)(mode - 2) <= 1;
    alphaTest = mode == 1;
    blendOn = 0;
    zfunc = 3;
    zupdate = 1;

    switch (mode) {
    case 0:
        func_800AA6AC(0);
        break;
    case 1:
    case 4:
        blendOn = 1;
        func_800AA680(1);
        func_800AA6AC(0);
        if (mode == 1) {
            zupdate = 0;
            func_800AA70C(0);
            func_800A87DC(4, 0, 0, 4, 0);
        }
        break;
    case 5:
        blendOn = 1;
        func_800AA680(1);
        func_800AA6AC(0);
        break;
    case 2:
        if (!gShadowOff) {
            zfunc = 4;
            func_800A7010(4, 0, 1, 1, 0, 0, 2);
            zupdate = 0;
            func_800AA680(0);
            func_800AA6AC(1);
            func_800AA62C(1, 1, 1, 0);
            cull = gCullBack;
            func_800A5F94(cull);
            W(L, 0xB8) = gShadowColor;
            func_800A85E8(0, L + 0xB8);
            func_800A8504(0, 0, 0, 0, 0, 0);
            func_800A8458(0, 7, 7, 7, 6);
        }
        break;
    case 3:
        if (!gShadowOff) {
            zfunc = 4;
            func_800AA680(0);
            zupdate = 0;
            func_800AA6AC(1);
            func_800AA62C(3, 1, 1, 0);
            cull = gCullFront;
            func_800A5F94(cull);
            W(L, 0xB8) = gShadowColor;
            func_800A85E8(0, L + 0xB8);
            func_800A8504(0, 0, 0, 0, 0, 0);
            func_800A8458(0, 7, 7, 7, 6);
        }
        break;
    }

    func_800A5F94(cull);
    cullDraw = cull;
    if (func_800B6E08() == 1) cullDraw = cull == gCullFront ? gCullBack : gCullFront;
    func_800AA6D8(1, zfunc, zupdate);

    if (mode == 0 || mode == 4 || mode == 2 || mode == 5) {
        for (p = start; p != end; p += stride) {
            uint8_t *d = (uint8_t *)W(p, 0);
            const float *M = (const float *)(d + 0x10);
            float *O = (float *)(d + 0x50);
            int r, c;
            for (r = 0; r < 3; r++)
                for (c = 0; c < 4; c++) {
                    float v = fmadds(M[c * 4 + 2], gView[8 + r], fmadds(M[c * 4 + 0], gView[0 + r], M[c * 4 + 1] * gView[4 + r]));
                    if (c == 3) v = v + gView[12 + r];
                    O[r * 4 + c] = v;
                }
        }
    }

    W(L, 0xF8) = alphaTest;
    loaded = 0;
    batchBase = 0;
    cached = L + 0xF0;
    for (p = start; p != end; p = (uint8_t *)W(L, 0x110)) {
        uint8_t *e, *draw;
        uint32_t flags, nTex, k;

        W(L, 0x110) = (uint32_t)(p + stride);
        if (batchBase >= loaded) {
            uint8_t *q = p;
            int32_t slot = 0;
            batchBase = 0;
            loaded = 0;
            if (p != end) {
                uint8_t *ent = (uint8_t *)W(p, 0);
                for (;;) {
                    uint8_t *dr = (uint8_t *)W(ent, 0x94);
                    if (dr && (H(dr, 0xC2) & 0x8000)) break;
                    func_800A8BA0((float *)(ent + 0x50), slot);
                    if (W(ent, 0) && (B(W(ent, 0), 0x30) & 4)) {
                        func_80092928((float *)(ent + 0x50), (float *)(L + 0xC0));
                        func_800A8BF0((float *)(L + 0xC0), slot);
                    }
                    slot += 3;
                    q += stride;
                    loaded += 3;
                    if (slot > 0x1D) break;
                    if (q == end) break;
                    ent = (uint8_t *)W(q, 0);
                }
            }
        }
        if (loaded > 0) func_800A8C40(batchBase);

        e = (uint8_t *)W(p, 0);
        batchBase += 3;
        draw = (uint8_t *)W(e, 0x94);
        flags = W(e, 0xC);
        gCurrentEntry = e;
        if (blendOn && (flags & 0x20000000)) func_800AA6D8(1, 7, zupdate);
        if (flags & 0x40000000) func_800BBCE8();
        if (flags & 0x10000000) func_800A8EB8(1);
        nTex = 0;
        if (W(e, 0) && W(W(e, 0), 0x20)) nTex = W(W(e, 0), 0x24);
        if (!depthPass) func_800B5F40(e);

        for (k = 0; k < nTex; k++) {
            uint8_t *tr = (uint8_t *)W(W(e, 0), 0x20) + k * 0x18;
            uint8_t *slots;
            uint8_t *texPair;
            uint8_t *sh;
            int32_t s;
            uint8_t *hdr;
            int bound2;

            if ((int32_t)(B(tr, 0x14) & 1) != (int32_t)W(L, 0xF8) && !(W(e, 0xC) & 0x08000000)) continue;
            if (!depthPass) func_800B5DBC((void *)W(e, 0x98), tr);
            if (draw && k == 0) {
                if (cull != cullDraw) func_800A5F94(cullDraw);
                if (W(draw, 0x138) == 0) func_800AEB34(draw);
            }
            slots = 0;
            if (draw && (H(draw, 0xC2) & 1)) slots = draw + 0x9C;
            texPair = 0;
            if (slots && k <= 7) {
                uint32_t i = (uint16_t)(H(tr, 0xC) - 1);
                if (i > 7) i = 0;
                texPair = (uint8_t *)W(slots, i * 4);
            }
            if (!texPair) {
                if (draw) {
                    uint8_t *anim = (uint8_t *)W(draw, 0xBC);
                    uint32_t n = W(anim, 0xC);
                    if (n) {
                        uint32_t id = H(tr, 0xC);
                        if ((int32_t)id != 0xFFFF && id != 0 && !(id > n)) {
                            uint8_t *tbl = (uint8_t *)W(anim, 0x10);
                            uint32_t off = ((id - 1) << 3) & 0x7FFF8;
                            int32_t v = W(tbl + off, 4);
                            if (v < 0) texPair = (uint8_t *)W(W(tbl, off), 0x20) + (v & 0xFFFF) * 12;
                        }
                    }
                }
                if (!texPair) texPair = (uint8_t *)W(tr, 8);
            }

            sh = (uint8_t *)W(tr, 0);
            s = -1;
            for (;;) {
                uint32_t o;
                s++;
                o = s * 8;
                if (W(cached, o) != W(W(sh, 0xC), o) || W(cached + o, 4) != W(W(sh, 0xC) + o, 4)) {
                    func_800A4A40();
                    func_800A4424((void *)W(sh, 0xC));
                    cached = (uint8_t *)W(sh, 0xC);
                }
                if (W(cached, s * 8) == 0xFF) break;
                if (W(W(sh, 0xC), s * 8) == 0xFF) break;
            }
            {
                uint32_t o = 0;
                do {
                    uint32_t attr = W(W(sh, 0xC), o);
                    if (attr) func_800A5270(attr, (void *)W(W(sh, 8) + o, 4), B(W(sh, 8), o));
                    o += 8;
                } while (W(W(sh, 0xC), o) != 0xFF);
            }

            hdr = 0;
            if (!depthPass) hdr = (uint8_t *)W(texPair, 0);
            bound2 = 0;
            if (!hdr) {
                func_800B3FCC(0);
            } else {
                uint8_t *ex = (uint8_t *)W(hdr, 0x28);
                if (ex && (uint32_t)B(ex, 1) - 8 <= 1) {
                    func_800A7970(ex + 0x10, 0);
                    if (W(ex, 0x1C)) func_800A7970((uint8_t *)W(ex, 0x1C) + 0x3C, 1);
                }
                func_800A78E4(hdr + 4, 0);
                if (ex && W(ex, 0x1C)) {
                    func_800A78E4((uint8_t *)W(ex, 0x1C) + 4, 1);
                    bound2 = 1;
                }
            }
            if (bound2) func_800B5FF4();
            if (draw) func_800B10D0(draw, tr, F(W(e, 0), 0x2C));
            else func_800D14E4((void *)W(sh, 0), W(sh, 4));
            if (bound2) func_800B5F94();
            if (draw && k == nTex - 1 && cull != cullDraw) func_800A5F94(cull);
        }

        if (blendOn && (W(e, 0xC) & 0x20000000)) func_800AA6D8(1, zfunc, zupdate);
        if (W(e, 0xC) & 0x40000000) func_800BBD28();
        if (W(e, 0xC) & 0x10000000) func_800A8EB8(0);
        if (gDebugBounds) func_800BC68C(e, 0, 0, 0, 0xFF);
    }

    if (mode == 3) {
        func_800AA6D8(1, 3, 1);
        func_800AA62C(1, 4, 5, 0);
        func_800A88AC(0, 0, 0, 4);
        func_800AA680(1);
        func_800AA6AC(0);
    }
    func_800AA6D8(1, 3, 1);
    if (alphaTest) {
        func_800AA70C(1);
        func_800A87DC(7, 0, 0, 7, 0);
    }
}

void func_800B9AA4(uint32_t token) {
    if ((token & 0xFF00) == 0xBA00) func_800BBCE4(token & 0xFF);
    else if (gDrawSyncCb) gDrawSyncCb(token);
}
}
