#include <stdint.h>

extern "C" {
struct D258Input { uint32_t self; uint32_t r28; uint32_t r29; };
struct D258Output { uint32_t r28; uint32_t r29; };
typedef int32_t (*PlayerQueryFn)(void *player_object);

void Func8004AFACD258QueryFlags(const D258Input *in, D258Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    if ((r29 & 0x00004000u) != 0) {
        if (*reinterpret_cast<int16_t *>(self + 0x13A) <= 0) {
            *reinterpret_cast<uint32_t *>(self + 0x13C) = 1;
        } else {
            r29 &= ~0x00004000u;
        }
    } else if (*reinterpret_cast<uint32_t *>(self + 0x13C) != 0) {
        uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
        void *player_object = player + 0x8770u;
        PlayerQueryFn query = reinterpret_cast<PlayerQueryFn>(0x8004577Cu);
        PlayerQueryFn carried = reinterpret_cast<PlayerQueryFn>(0x800457A4u);
        if (query(player_object) != 0) {
            r29 |= 0x00100000u;
        } else if (carried(player_object) != 0) {
            r29 |= 0x00000020u;
            r29 |= 0x00000080u;
            r29 |= 0x00000040u;
        }
        *reinterpret_cast<uint32_t *>(self + 0x13C) = 0;
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
