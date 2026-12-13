// PSR frustum helpers. 0x800BC160 normalises a plane by the length of all four components (sqrtf 0x800810E4),
// reporting a degenerate plane (0x800F869C) and replacing it with (0, 0, 0, 1). 0x800BC3F4 builds the six view
// planes (camera 0x801F932C with projection 0x801F9330 through 0x800B7058, planes 0x800BC22C into 0x801F93A0) and
// records for each plane whether its normal's x / y / z are non-negative (0x801F9400 / 0x801F9418 / 0x801F9430),
// then clears the cull counters (0x80189C0C, 0x80189C10).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define PLANES 0x801F93A0u

extern "C" {
float func_800810E4(float x);                                   // sqrtf
void func_8008A9B4(const char *fmt, ...);                       // OSReport
void func_800B7058(void *out, uint32_t cam, uint32_t proj);
void func_800BC22C(uint32_t planes, void *m, int normalise);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" void func_800BC160(float *pl) {
    volatile float *p = pl;
    float yy = p[1] * p[1];
    float s = fmadds(p[0], p[0], yy);
    s = fmadds(p[2], p[2], s);
    s = fmadds(p[3], p[3], s);
    float len = func_800810E4(s);
    float zero = F(0x800F86BCu);
    if (len == zero) {
        func_8008A9B4((const char *)0x800F869Cu);
        p[2] = zero;
        p[0] = zero;
        p[3] = F(0x800F86C0u);
        p[1] = zero;
        return;
    }
    float inv = F(0x800F86C0u) / len;
    float x = p[0], y = p[1], z = p[2], w = p[3];
    p[0] = x * inv;
    p[3] = w * inv;
    p[1] = y * inv;
    p[2] = z * inv;
}

extern "C" void func_800BC3F4(void) {
    uint8_t m[0x40];
    func_800B7058(m, W(0x801F932Cu), W(0x801F9330u));
    func_800BC22C(PLANES, m, 1);
    float zero = F(0x800F86C4u);
    for (uint16_t k = 0; k <= 5; k++) {
        float a = F(PLANES + k * 16), b = F(PLANES + 4 + k * 16), c = F(PLANES + 8 + k * 16);
        W(0x801F9430u + k * 4) = c >= zero;
        W(0x801F9400u + k * 4) = a >= zero;
        W(0x801F9418u + k * 4) = b >= zero;
    }
    W(0x80189C0Cu) = 0;
    W(0x80189C10u) = 0;
}
