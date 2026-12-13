// PSR sprite submit (0x800B42EC). For a sprite {texture set +0, image index +4 (0xFFFF = untextured), texel rect
// u0 +6, v0 +8, u1 +0xA, v1 +0xC} it normalises the rect by the image size (1 << the image's log2 width / height,
// 1x1 when untextured; nothing is drawn without a texture set or image table), scales the optional four 0..127
// colour components to 0..255 and passes both to the sprite renderer (0x800B40C4).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))

extern "C" void func_800B40C4(void *quad, void *colour);

static inline uint32_t scale(uint8_t c) { return c <= 0x7E ? (uint32_t)(c << 1) & 0xFE : 0xFF; }

extern "C" void func_800B42EC(uint8_t *spr, uint32_t *colour) {
    uint32_t quad[6];
    uint32_t col[4];
    volatile uint32_t *q = quad;
    uint32_t tex = W(spr + 0);
    uint32_t idx = H(spr + 4);
    q[0] = tex;
    q[1] = idx;
    if (tex == 0)
        return;
    uint32_t w, h;
    if (idx == 0xFFFF) {
        h = 1;
        w = 1;
    } else {
        uint32_t images = W(tex + 0x20);
        if (images == 0)
            return;
        uint32_t img = W(images + W(W(tex + 0x10) + idx * 8 + 4) * 0xC);
        w = 1u << B(img + 0x25);
        h = 1u << B(img + 0x24);
    }
    float inv_h = F(0x800F7D60u) / (float)h;
    float inv_w = F(0x800F7D60u) / (float)w;
    float u0 = (float)H(spr + 6), v0 = (float)H(spr + 8), u1 = (float)H(spr + 0xA), v1 = (float)H(spr + 0xC);
    *(volatile float *)&q[4] = u1 * inv_h;
    *(volatile float *)&q[5] = v1 * inv_w;
    *(volatile float *)&q[2] = u0 * inv_h;
    *(volatile float *)&q[3] = v0 * inv_w;
    if (colour != 0) {
        volatile uint32_t *c = col;
        c[0] = colour[0];
        c[3] = colour[3];
        c[1] = colour[1];
        c[2] = colour[2];
        uint32_t r = scale(((volatile uint8_t *)c)[3]);
        uint32_t g = scale(((volatile uint8_t *)c)[7]);
        uint32_t b = scale(((volatile uint8_t *)c)[11]);
        uint32_t a = scale(((volatile uint8_t *)c)[15]);
        c[0] = r;
        c[1] = g;
        c[2] = b;
        c[3] = a;
    }
    func_800B40C4((void *)q, colour ? col : 0);
}
