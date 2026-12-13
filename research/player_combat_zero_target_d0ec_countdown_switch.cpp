#include <stdint.h>

extern "C" {
struct D0ECInput { uint32_t self; uint32_t r28; uint32_t r29; };
struct D0ECOutput { uint32_t r28; uint32_t r29; };
typedef int32_t (*PlayerQueryFn)(void *player_object);

void Func8004AFACD0ECSwitch(const D0ECInput *in, D0ECOutput *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    if (*reinterpret_cast<uint32_t *>(self + 0x30C) != 0) {
        uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
        if (player[0xB383] == 8) {
            int16_t countdown = *reinterpret_cast<int16_t *>(self + 0x2F4);
            if (countdown == 0) {
                *reinterpret_cast<volatile uint32_t *>(0x8017F108u) = 1;
                *reinterpret_cast<int16_t *>(self + 0x2F4) = -1;
            } else if (countdown > 0) {
                *reinterpret_cast<int16_t *>(self + 0x2F4) = static_cast<int16_t>(countdown - 1);
            }
        } else if (player[0xB383] == 1 && player[0x87AE] != 0x63) {
            PlayerQueryFn query = reinterpret_cast<PlayerQueryFn>(0x8004577Cu);
            if (query(player + 0x8770u) != 0) {
                // Property table lookup: game globals -> environment -> object's property pointer.
                uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
                uint8_t *environment = *reinterpret_cast<uint8_t **>(game + 0x2D87Cu);
                uint8_t *property = *reinterpret_cast<uint8_t **>(
                    environment + 0x3E40u + static_cast<uint32_t>(player[0x87AE]) * 0x1BB0u);
                if (property[0x85] == 2) {
                    r29 &= ~0x00100000u;
                    r29 &= ~0x00004000u;
                    r29 &= ~0x00080000u;
                    r28 |= 0x00000020u;
                }
            }
        }
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
