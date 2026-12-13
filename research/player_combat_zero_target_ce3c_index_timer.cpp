#include <stdint.h>

extern "C" {
struct CE3CInput { uint32_t self; uint32_t r22; uint32_t r28; uint32_t r29; };
struct CE3COutput { uint32_t r28; uint32_t r29; };

void Func8004AFACCE3CIndexTimer(const CE3CInput *in, CE3COutput *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    if ((in->r22 & 1u) != 0) {
        int32_t index = static_cast<int16_t>(*reinterpret_cast<uint16_t *>(self + 0x48));
        if (index == -1) {
            // Re-arm the index from the signed byte at 0x2E7 and the low halfword of u8FramesPerSecond.
            int32_t percent_left = 100 - static_cast<int8_t>(self[0x2E7]);
            uint32_t fps = *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
            uint32_t scaled = static_cast<uint32_t>(percent_left) * fps;
            uint32_t quotient = static_cast<uint32_t>(
                (static_cast<uint64_t>(scaled) * 0x51EB851Fu) >> 32) >> 3;
            uint16_t base = static_cast<uint16_t>(fps & 0xFFFFu);
            *reinterpret_cast<uint16_t *>(self + 0x48) = static_cast<uint16_t>(base + quotient);
        } else if (index > 0) {
            *reinterpret_cast<uint16_t *>(self + 0x48) = static_cast<uint16_t>(index - 1);
        } else {
            r29 |= 0x40000000u;
        }
    } else {
        *reinterpret_cast<uint16_t *>(self + 0x48) = 0xFFFFu;
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
