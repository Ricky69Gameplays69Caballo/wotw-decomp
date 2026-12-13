#include <stdint.h>

extern "C" {
struct CEBCInput { uint32_t self; uint32_t r28; uint32_t r29; };
struct CEBCOutput { uint32_t r28; uint32_t r29; };
typedef int32_t (*RandomNumberFn)(int32_t low, int32_t high);

// Float constant from the original DOL data: 0x800F4AF8 = 100.0f.
static inline float ConstF32(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}

void Func8004AFACCEBCPlayerCountdown(const CEBCInput *in, CEBCOutput *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
    if (player[0x8740] == 0x2F) {
        if (*reinterpret_cast<int16_t *>(self + 0x58) <= 0) {
            self[0x5A] = static_cast<uint8_t>(1 - self[0x5A]);
            RandomNumberFn random_number = reinterpret_cast<RandomNumberFn>(0x80004C18u);
            int32_t roll = random_number(50, 100);
            uint32_t fps = *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
            uint32_t product = fps * static_cast<uint32_t>(roll);
            float scaled = static_cast<float>(product) / ConstF32(0x800F4AF8u);
            *reinterpret_cast<uint16_t *>(self + 0x58) = static_cast<uint16_t>(static_cast<int32_t>(scaled));
        }
        uint16_t countdown = *reinterpret_cast<uint16_t *>(self + 0x58);
        *reinterpret_cast<uint16_t *>(self + 0x58) = static_cast<uint16_t>(countdown - 1);
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
