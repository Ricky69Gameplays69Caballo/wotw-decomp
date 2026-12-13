// Load the model-view matrix (0x800B8D34, func_800B8D34): out = camera (0x801F7A8C, 4x4) applied to the 4x4 model matrix m,
// written as the GX 3x4 position matrix at 0x801F7A28, then loaded into slot 0 and made current.
#include <stdint.h>
extern "C" {

void func_800A8BA0(float *mtx, uint32_t id);    // GXLoadPosMtxImm
void func_800A8C40(uint32_t id);                // GXSetCurrentMtx

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

#define S(off) (*(const float *)((const uint8_t *)m + (off)))
#define V(off) (*(const float *)(0x801F7A8Cu + (off)))
#define D(off) (*(float *)(0x801F7A28u + (off)))

void func_800B8D34(const float *m) {
    D(0x0) = fmadds(S(0x8), V(0x20), fmadds(S(0x0), V(0x0), (S(0x4) * V(0x10))));
    D(0x4) = fmadds(S(0x18), V(0x20), fmadds(S(0x10), V(0x0), (S(0x14) * V(0x10))));
    D(0x8) = fmadds(S(0x28), V(0x20), fmadds(S(0x20), V(0x0), (S(0x24) * V(0x10))));
    D(0xC) = (fmadds(S(0x38), V(0x20), fmadds(S(0x30), V(0x0), (S(0x34) * V(0x10)))) + V(0x30));
    D(0x10) = fmadds(S(0x8), V(0x24), fmadds(S(0x0), V(0x4), (S(0x4) * V(0x14))));
    D(0x14) = fmadds(S(0x18), V(0x24), fmadds(S(0x10), V(0x4), (S(0x14) * V(0x14))));
    D(0x18) = fmadds(S(0x28), V(0x24), fmadds(S(0x20), V(0x4), (S(0x24) * V(0x14))));
    D(0x1C) = (fmadds(S(0x38), V(0x24), fmadds(S(0x30), V(0x4), (S(0x34) * V(0x14)))) + V(0x34));
    D(0x20) = fmadds(S(0x8), V(0x28), fmadds(S(0x0), V(0x8), (S(0x4) * V(0x18))));
    D(0x24) = fmadds(S(0x18), V(0x28), fmadds(S(0x10), V(0x8), (S(0x14) * V(0x18))));
    D(0x28) = fmadds(S(0x28), V(0x28), fmadds(S(0x20), V(0x8), (S(0x24) * V(0x18))));
    D(0x2C) = (fmadds(S(0x38), V(0x28), fmadds(S(0x30), V(0x8), (S(0x34) * V(0x18)))) + V(0x38));
    func_800A8BA0((float *)0x801F7A28u, 0);
    func_800A8C40(0);
}
}

