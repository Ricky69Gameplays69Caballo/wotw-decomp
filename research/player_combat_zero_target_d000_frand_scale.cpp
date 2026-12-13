#include <stdint.h>

extern "C" {
struct D000Input { uint32_t self; uint32_t r28; uint32_t r29; };
struct D000Output { uint32_t r28; uint32_t r29; };
typedef float (*FrandFn)(void);

// Float constants are read from the original DOL data: 0x800F4AD0 = 0.0f, 0x800F4AE0 = 1.0f,
// 0x800F4AE4 = 0.5f, 0x800F4B28 = 15.0f, 0x800F4B48 = 40.0f.
static inline float ConstF32(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}

void Func8004AFACD000FrandScale(const D000Input *in, D000Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    if (*reinterpret_cast<uint32_t *>(self + 0x300) != 0) {
        r29 &= ~1u;
        float value = *reinterpret_cast<float *>(self + 0x2CC);
        if (value < ConstF32(0x800F4AD0u)) {
            uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
            if (*reinterpret_cast<float *>(self + 0x8C) < ConstF32(0x800F4B48u) &&
                *reinterpret_cast<int32_t *>(player + 0x87D8) == 0 &&
                player[0xB36C] != 2 &&
                player[0x87AE] == 0x63) {
                r29 |= 0x00040000u;
                if ((*reinterpret_cast<uint16_t *>(player + 0x873C) & 0x800u) != 0) {
                    FrandFn frand = reinterpret_cast<FrandFn>(0x80004B70u);
                    float fps = static_cast<float>(*reinterpret_cast<volatile uint32_t *>(0x800FC960u));
                    *reinterpret_cast<float *>(self + 0x2CC) =
                        (frand() + ConstF32(0x800F4AE4u)) * (fps * ConstF32(0x800F4B28u));
                }
            }
        } else {
            *reinterpret_cast<float *>(self + 0x2CC) = value - ConstF32(0x800F4AE0u);
        }
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
