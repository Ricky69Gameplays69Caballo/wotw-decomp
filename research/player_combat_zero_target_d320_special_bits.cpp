#include <stdint.h>

extern "C" {
struct D320Input { uint32_t self; uint32_t r28; uint32_t r29; };
struct D320Output { uint32_t r28; uint32_t r29; };

void Func8004AFACD320SpecialBits(const D320Input *in, D320Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
    *reinterpret_cast<uint16_t *>(player + 0x873C) = 0;

    if ((r29 & 0x00080000u) != 0) {
        r29 &= ~0x00000020u;
        r29 &= ~0x00000040u;
        r29 &= ~0x00000080u;
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
