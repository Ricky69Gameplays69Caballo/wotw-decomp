#include <stdint.h>

extern "C" {
struct CBA0Input { uint32_t self; uint32_t r28; uint32_t r29; };
struct CBA0Output { uint32_t r28; uint32_t r29; };

// 0x800F4AD0 = 0.0f and 0x800F4AE0 = 1.0f in the original DOL data.
static inline float ConstF32(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}

void Func8004AFACCBA0TimerDecay(const CBA0Input *in, CBA0Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;
    float timer = *reinterpret_cast<float *>(self + 0x14);

    if (timer > ConstF32(0x800F4AD0u)) {
        float next = timer - ConstF32(0x800F4AE0u);
        *reinterpret_cast<float *>(self + 0x14) = next;
        if (next > ConstF32(0x800F4AD0u)) {
            if (self[0x41] == 1) {
                r29 |= 0x800u;
            }
        } else {
            if (self[0x41] == 1) {
                r29 |= 0x1000u;
            }
            self[0x41] = 0;
        }
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
