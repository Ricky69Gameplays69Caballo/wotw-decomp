// PSR_SFX_RenderInterfaceFlat (0x800B44EC). Draws an interface quad through the sprite renderer (0x800B40C4) with
// the full 0..1 texture range; with image index 0xFFFF the far corner becomes the image's pixel size instead
// (1 << its log2 height / width, looked up through the index table at entry 0xFFFF). The optional four 0..127
// colour components are scaled to 0..255.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))

extern "C" void func_800B40C4(void *quad, void *colour);

static inline uint32_t scale(uint8_t c) { return c <= 0x7E ? (uint32_t)(c << 1) & 0xFE : 0xFF; }

extern "C" void func_800B44EC(uint32_t tex, uint32_t idx, uint32_t *colour) {
    uint32_t quad[6];
    uint32_t col[4];
    volatile uint32_t *q = quad;
    float zero = F(0x800F7D64u), one = F(0x800F7D68u);
    *(volatile float *)&q[3] = zero;
    *(volatile float *)&q[5] = one;
    *(volatile float *)&q[2] = zero;
    *(volatile float *)&q[4] = one;
    if (tex == 0) {
        q[1] = 0;
        q[0] = 0;
    } else {
        q[0] = tex;
        q[1] = idx;
        if (idx == 0xFFFF) {
            uint32_t img = W(W(tex + 0x20) + W(W(tex + 0x10) + 0xFFFF * 8 + 4) * 0xC);
            uint32_t h = 1u << B(img + 0x24);
            uint32_t w = 1u << B(img + 0x25);
            *(volatile float *)&q[4] = (float)h;
            *(volatile float *)&q[5] = (float)w;
        }
    }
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
