#include <stdint.h>

extern "C" {
struct CC10Input { uint32_t self; uint32_t r28; uint32_t r29; };
struct CC10Output { uint32_t r28; uint32_t r29; };
typedef int32_t (*RandomNumberFn)(int32_t low, int32_t high);

// Float constants are read from the original DOL data: 0x800F4AD0 = 0.0f, 0x800F4AE0 = 1.0f,
// 0x800F4AF8 is the 100.0f reroll divisor.
static inline float ConstF32(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}

void Func8004AFACCC10CountdownReroll(const CC10Input *in, CC10Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
    if (player[0x87AF] == 7) {
        uint32_t fps = *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
        float countdown = *reinterpret_cast<float *>(self + 0x2C4)
            - ConstF32(0x800F4AE0u) / static_cast<float>(fps);
        *reinterpret_cast<float *>(self + 0x2C4) = countdown;
        if (countdown == ConstF32(0x800F4AD0u) || countdown < ConstF32(0x800F4AD0u)) {
            RandomNumberFn random_number = reinterpret_cast<RandomNumberFn>(0x80004C18u);
            int32_t roll = random_number(0, 100);
            float timer = static_cast<float>(roll) / ConstF32(0x800F4AF8u) + ConstF32(0x800F4AE0u);
            *reinterpret_cast<float *>(self + 0x2C4) = timer;
            r29 |= 0x00100000u;
        }
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
