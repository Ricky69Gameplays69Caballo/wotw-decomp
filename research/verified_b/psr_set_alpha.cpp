// PSR_SetObjectAlpha (0x800B1F58). Unless the model is locked (header +0x30 bit 2), scales the 0..127 alpha to
// 0..255 and applies it to every mesh (header +0x20, 0x18 each, +0x24 count): meshes whose vertex format (+0x14
// bits 0x06000000) is not per-vertex colour take it as their material alpha (+0x16); for per-vertex colour meshes
// it finds the colour attribute (type 0xB in the attribute list) and, when its array is RGBA8 (format 4), writes the
// alpha into every colour and flushes the array. Each touched mesh, and finally the model, is marked translucent
// (bit 0 of +0x14 / +0x30) unless the alpha is opaque and the object is not forced translucent (bit 0x80).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))

extern "C" void func_80089D50(void *addr, uint32_t len);       // DCStoreRange

static inline void mark(uint32_t flags_addr, uint8_t alpha) {
    uint8_t f = B(flags_addr);
    if (alpha == 0xFF && !(f & 0x80))
        f &= 0xFE;
    else
        f |= 1;
    B(flags_addr) = f;
}

extern "C" void func_800B1F58(void *scene, uint32_t *geometry, uint32_t alpha) {
    uint32_t hdr = *(volatile uint32_t *)geometry;
    if (B(hdr + 0x30) & 2)
        return;
    int changed = 0;
    uint8_t a = alpha <= 0x7E ? alpha * 2 : 0xFF;
    if (hdr == 0 || W(hdr + 0x20) == 0)
        return;
    for (uint32_t i = 0; i < W(hdr + 0x24); i++) {
        uint32_t m = W(hdr + 0x20) + i * 0x18;
        if ((W(m + 0x14) & 0x06000000u) != 0x04000000u) {
            B(m + 0x16) = a;
            changed = 1;
        } else {
            uint32_t d = W(m);
            uint32_t attrs = W(d + 0xC);
            uint8_t k = 1;
            int found = 0;
            uint32_t t = W(attrs + 8);
            while (t != 0xFF) {
                if (t == 0xB) {
                    found = 1;
                    break;
                }
                k = (uint8_t)(k + 1);
                t = W(W(d + 0xC) + k * 8);
            }
            if (!found)
                continue;
            uint32_t desc = W(d + 8) + k * 8;
            if (B(desc) != 4)
                continue;
            uint16_t cnt = H(desc + 2);
            changed = 1;
            uint32_t p = W(desc + 4);
            for (uint32_t j = 0; j < cnt; j++, p += 4)
                B(p + 3) = a;
            func_80089D50((void *)W(W(d + 8) + k * 8 + 4), (cnt * 4 + 0x20) & 0x7FFE0u);
        }
        mark(m + 0x14, a);
    }
    if (changed)
        mark(hdr + 0x30, a);
}
