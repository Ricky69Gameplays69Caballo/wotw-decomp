// PSR effect emitter spawn (0x800BA8A4). Reserves up to 36 particles (0x800BA6BC); on success fills the next
// emitter record (effect state 0x801F7D64 +0x1C, 32 bytes each, count +0x20): type +0, age +2, texture set +4 (when
// an image is given), image +8, inverse texture width / height +0xC / +0x10 (0x800B42A4 / 0x800B425C), UV offset
// scaled by them +0x14 / +0x18, first particle +0x1C, particle count / live count +0x1E / +0x1F; copies the
// particle templates (0x1C each, to +0x18) and the optional per-particle data (template-sized, to +0), marks the
// slots used and live (3) and counts the emitter. Returns the particle count, 0 on failure.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define SFX 0x801F7D64u

extern "C" {
uint32_t func_800BA6BC(uint32_t n);                             // particle range allocator
uint32_t func_800B42A4(uint32_t tex, uint32_t img);              // texture width
uint32_t func_800B425C(uint32_t tex, uint32_t img);              // texture height
void *func_800827D0(void *dst, const void *src, uint32_t n);    // memcpy
}

extern "C" uint32_t func_800BA8A4(uint16_t type, uint32_t tex, uint32_t unused, uint32_t img, uint32_t n,
                                  void *particles, void *data, uint32_t u, uint32_t v) {
    if (n > 0x24)
        n = 0x24;
    if (n == 0)
        return 0;
    uint32_t base = func_800BA6BC(n);
    if (base == 0xFFFFFFFF)
        return 0;
    uint32_t e = W(SFX + 0x1C) + W(SFX + 0x20) * 32;
    B(e + 0x1E) = n;
    B(e + 0x1F) = n;
    if (img != 0)
        W(e + 4) = tex;
    W(e + 8) = img;
    H(e + 0) = type;
    H(e + 0x1C) = base;
    H(e + 2) = 0;
    float one = F(0x800F8528u);
    F(e + 0xC) = one / (float)func_800B42A4(tex, img);
    float inv_h = one / (float)func_800B425C(tex, img);
    F(e + 0x10) = inv_h;
    F(e + 0x14) = (float)u * F(e + 0xC);
    F(e + 0x18) = (float)(uint16_t)v * inv_h;
    func_800827D0((void *)(W(SFX + 0x18) + base * 0x1C), particles, n * 0x1C);
    if (data != 0 && W(SFX) != 0) {
        uint32_t size = H(SFX + 4);
        func_800827D0((void *)(W(SFX) + base * size), data, n * size);
    }
    for (uint32_t k = 0; k < n; k++)
        H(W(SFX + 0x14) + (base + k) * 4) = 3;
    W(SFX + 0x20) = W(SFX + 0x20) + 1;
    return n;
}
