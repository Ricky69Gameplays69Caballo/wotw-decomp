#include <stdint.h>

extern "C" {
struct CCC8Input { uint32_t self; uint32_t r28; uint32_t r29; };
struct CCC8Output { uint32_t r28; uint32_t r29; };

// Float constants are read from the original DOL data: 0x800F4AF8 = 100.0f, 0x800F4B44 = 50.0f.
static inline float ConstF32(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}

void Func8004AFACCCC8StatusFlags(const CCC8Input *in, CCC8Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
    if (*reinterpret_cast<float *>(player + 0x87D4) == ConstF32(0x800F4AF8u) &&
        *reinterpret_cast<int32_t *>(player + 0x87D8) == 0 &&
        *reinterpret_cast<float *>(self + 0x8C) > ConstF32(0x800F4B44u)) {
        if (*reinterpret_cast<uint32_t *>(self + 0x30C) == 0) {
            r29 |= 0x8000u;
        } else if (*reinterpret_cast<uint32_t *>(self + 0x308) == 0) {
            r28 |= 0x40u;
        }
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
