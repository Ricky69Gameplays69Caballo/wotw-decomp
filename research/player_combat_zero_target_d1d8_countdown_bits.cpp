#include <stdint.h>

extern "C" {
struct D1D8Input { uint32_t self; uint32_t r28; uint32_t r29; };
struct D1D8Output { uint32_t r28; uint32_t r29; };

void Func8004AFACD1D8CountdownBits(const D1D8Input *in, D1D8Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    int32_t countdown = *reinterpret_cast<int16_t *>(self + 0x13A);
    if (countdown > 0) {
        *reinterpret_cast<uint16_t *>(self + 0x13A) = static_cast<uint16_t>(countdown - 1);
    }

    // The four bit tests (r29 bits 20, 6, 7 and 5) all branch to the same store of 20.
    if ((r29 & 0x00100000u) != 0 || (r29 & 0x00000040u) != 0 ||
        (r29 & 0x00000080u) != 0 || (r29 & 0x00000020u) != 0) {
        *reinterpret_cast<uint16_t *>(self + 0x13A) = 0x14u;
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
