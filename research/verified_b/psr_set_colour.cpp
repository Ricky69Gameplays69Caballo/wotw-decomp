// PSR set object colour (0x800B2124). For every mesh of the model with a colour attribute (type 0xB) it writes the
// 0..127 colour, scaled to 0..255, into every vertex colour (RGB565 halfwords, RGB8 triples or the RGB of RGBA8)
// and flushes the array. As in the original, the scaling is applied again for each coloured mesh (the scaled values
// replace the arguments), and the flush length is (count * bytes + 0x1F) with bit 0x20 cleared.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))

extern "C" void func_80089D50(void *addr, uint32_t len);       // DCStoreRange

static inline uint8_t scale(uint32_t c) { return c <= 0x7E ? c * 2 : 0xFF; }

extern "C" void func_800B2124(uint32_t *geometry, uint32_t r, uint32_t g, uint32_t b) {
    uint32_t hdr = *(volatile uint32_t *)geometry;
    for (uint32_t i = 0; i < W(hdr + 0x24); i++) {
        uint32_t d = W(W(hdr + 0x20) + i * 0x18);
        uint8_t k = 1;
        int found = 0;
        uint32_t t = W(W(d + 0xC) + 8);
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
        r = scale(r);
        g = scale(g);
        b = scale(b);
        uint32_t desc = W(d + 8) + k * 8;
        uint8_t fmt = B(desc);
        uint16_t cnt = H(desc + 2);
        uint32_t p = W(desc + 4);
        if (fmt == 2) {
            uint16_t v = ((r << 8) & 0xF800) | ((g << 3) & 0x07E0) | (b >> 3);
            for (uint32_t j = 0; j < cnt; j++, p += 2)
                H(p) = v;
        } else if (fmt == 3) {
            for (uint32_t j = 0; j < cnt; j++, p += 3) {
                B(p + 0) = r;
                B(p + 1) = g;
                B(p + 2) = b;
            }
        } else if (fmt == 4) {
            for (uint32_t j = 0; j < cnt; j++, p += 4) {
                B(p + 0) = r;
                B(p + 1) = g;
                B(p + 2) = b;
            }
        }
        uint32_t d8 = W(d + 8) + k * 8;
        func_80089D50((void *)W(d8 + 4), (cnt * B(d8) + 0x1F) & ~0x20u);
    }
}
