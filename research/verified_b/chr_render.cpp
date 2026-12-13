// CHR_RenderSkinnedCharacterWithJointset (0x800B0BDC): queues one skinned character into the CHR draw list (0x13C-byte entries):
// picks the LOD, copies the instance state, attaches the cached light set, snapshots the joint matrices (optionally remapped
// through a joint set) and resolves up to eight texture-animation slots.
#include <stdint.h>
extern "C" {

void func_800B9E08(int err);                                       // CHR error report
void func_800B6AA8(uint8_t *draw, uint32_t model, uint8_t *lod);   // draw entry setup
uint8_t *func_800B5B04(void);                                      // light-set allocation
void *func_800AEC50(uint32_t joints);                              // per-frame matrix buffer allocation
void *func_800827D0(void *dst, const void *src, uint32_t n);       // memcpy
void func_800B0A28(void *mtx, uint8_t *chr, uint32_t jointSet);    // apply joint set

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define B(p, off) (*(uint8_t *)((uint8_t *)(p) + (off)))

#define gDrawCount (*(uint32_t *)0x80188638u)
#define gDrawList (*(uint8_t **)0x8018863Cu)
#define gLightTemplate (*(uint8_t **)0x80188644u)
#define gLightCache (*(uint8_t **)0x80188648u)
#define gDrawMax (*(uint32_t *)0x801888BCu)

void CHR_RenderSkinnedCharacterWithJointset(void *mtx, uint8_t *chr, uint8_t *inst) {
    uint32_t model = W(inst, 0);
    uint32_t count;
    uint16_t lod;
    uint8_t *d;
    int k;

    if (!W(chr, 8)) return;
    count = gDrawCount;
    if (count >= gDrawMax) {
        func_800B9E08(0xE);
        return;
    }
    lod = H(inst, 0x22);
    if (lod >= W(chr, 0)) lod = (uint16_t)(H(chr, 2) - 1);
    d = gDrawList + count * 0x13C;
    func_800B6AA8(d, model, (uint8_t *)W(chr, 0x14) + lod * 0x34);
    B(d, 0x90) = B(W(chr, 8) + lod * 0x9C, 0x90);
    if (H(inst, 0x26) & 0x10) W(d, 0xC) |= 0x10000000;
    else W(d, 0xC) &= ~0x10000000u;
    for (k = 0; k < 0x70; k += 4) W(d, 0xC4 + k) = W(inst, k);
    H(d, 0xC0) = lod;
    W(d, 0x98) = 0;
    W(d, 0xBC) = (uint32_t)chr;
    W(d, 0x138) = (uint32_t)mtx;
    W(d, 0x94) = (uint32_t)d;
    W(d, 0x134) = (uint32_t)chr;

    if (gLightTemplate && (B(W(d, 0), 0x30) & 4)) {
        if (!gLightCache) {
            gLightCache = func_800B5B04();
            for (k = 0; k < 0xF8; k += 4) W(gLightCache, k) = W(gLightTemplate, k);
        }
        W(d, 0x98) = (uint32_t)gLightCache;
    }

    if (mtx) {
        void *buf = func_800AEC50(H(chr, 0x30));
        if (!buf) return;
        func_800827D0(buf, mtx, H(chr, 0x30) << 6);
        if (B(inst, 0x24) != 0xFF) func_800B0A28(buf, chr, B(inst, 0x24));
        W(d, 0x138) = (uint32_t)buf;
    }

    for (k = 7; k >= 0; k--) W(d, 0x9C + 4 * k) = 0;
    H(d, 0xC2) = 0;
    if (B(W(W(W(W(d, 0x134), 0x18), 0), 8), 0) == 1) H(d, 0xC2) = 0x8000;
    if (W(inst, 4)) {
        uint16_t n = H(W(inst, 4), 6);
        for (k = 0; k < 8; k++) {
            uint16_t idx = H(inst, 8 + 2 * k);
            uint32_t v = 0;
            if (idx < n) {
                uint8_t *o = (uint8_t *)W(inst, 4);
                v = W(o, 0x20) + W(W(o, 0x10) + idx * 8, 4) * 12;
            }
            W(d, 0x9C + 4 * k) = v;
        }
        H(d, 0xC2) |= 1;
    }
    gDrawCount++;
}
}
