#include <stdint.h>

extern "C" {
struct CDE8Input { uint32_t self; uint32_t r28; uint32_t r29; };
struct CDE8Output { uint32_t r28; uint32_t r29; };
typedef int32_t (*PlayerQueryFn)(void *player_object);

void Func8004AFACCDE8StoredFlag(const CDE8Input *in, CDE8Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    if (*reinterpret_cast<uint32_t *>(self + 0x2DC) != 0) {
        uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
        bool clear_stored = player[0x87AE] == 0x63;
        if (!clear_stored) {
            PlayerQueryFn query = reinterpret_cast<PlayerQueryFn>(0x8004577Cu);
            if (query(player + 0x8770u) == 0) {
                clear_stored = true;
            } else {
                r29 |= 0x00100000u;
            }
        }
        if (clear_stored) {
            *reinterpret_cast<uint32_t *>(self + 0x2DC) = 0;
            r29 |= 0x00020000u;
        }
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
