// PSR fog and depth sort. 0x800BBD28 programs GX fog (0x800AA2E4) from the fog block at 0x801F9210: disabled (all
// zero, colour from an uninitialised stack word as in the original) when its enable word is 0, otherwise linear fog
// (type 2) over the block's start / end (+8 / +0xC) scaled by 0x80188848, with near plane 0x80188844 and its colour
// bytes (+4..+6) at full alpha. 0x800BBF20 gives every sort entry (list 0x801F9338 count +4, entries 0x801F933C of
// {object, depth}) its view depth (object position +0x40..+0x4C dotted with the view matrix 0x801F932C's Z column
// +8 / +0x18 / +0x28 / +0x38; NaN becomes 0) and sorts the range (0x800BBFE0).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define FOG 0x801F9210u

extern "C" {
void func_800AA2E4(int type, float start, float end, float nearz, float farz, uint32_t *colour);   // GXSetFog
void func_800BBFE0(int lo, int hi);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" void func_800BBD28(void) {
    uint32_t arg, colour;
    int type = W(FOG) != 0 ? 2 : 0;
    if (type == 0) {
        float z = F(0x800F864Cu);
        *(volatile uint32_t *)&arg = *(volatile uint32_t *)&colour;
        func_800AA2E4(0, z, z, z, z, &arg);
        return;
    }
    volatile uint8_t *c = (volatile uint8_t *)&colour;
    c[0] = B(FOG + 4);
    c[3] = 0xFF;
    c[1] = B(FOG + 5);
    c[2] = B(FOG + 6);
    float scale = F(0x80188848u);
    float end = F(FOG + 0xC) * scale;
    float nearz = F(0x80188844u);
    float start = F(FOG + 8) * scale;
    *(volatile uint32_t *)&arg = colour;
    func_800AA2E4(2, start, end, nearz, scale, &arg);
}

extern "C" void func_800BBF20(void) {
    uint32_t count = W(W(0x801F9338u) + 4);
    if (count != 0) {
        uint32_t cam = W(0x801F932Cu);
        float nan_depth = F(0x800F868Cu);
        uint32_t it = W(0x801F933Cu);
        for (uint32_t i = 0; i < count; i++, it += 8) {
            uint32_t obj = W(it);
            float zy = F(obj + 0x44) * F(cam + 0x18);
            float z = fmadds(F(obj + 0x40), F(cam + 8), zy);
            z = fmadds(F(obj + 0x48), F(cam + 0x28), z);
            z = fmadds(F(obj + 0x4C), F(cam + 0x38), z);
            F(it + 4) = z;
            if (W(it + 4) == 0x7FC00000u)
                F(it + 4) = nan_depth;
        }
    }
    func_800BBFE0(0, (int)W(W(0x801F9338u) + 4) - 1);
}
