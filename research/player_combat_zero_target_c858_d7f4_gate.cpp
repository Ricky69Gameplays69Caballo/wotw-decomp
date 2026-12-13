#include <stdint.h>

extern "C" {
struct C858Input { uint32_t self; uint32_t r28; uint32_t r29; };
struct C858Output { uint32_t route; uint32_t r28; uint32_t r29; };
typedef void (*D7F4Fn)(void *);

void Func8004AFACC858D7F4Gate(const C858Input *in, C858Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r29 = in->r29;
    if (self[0x40] == 2 &&
        *reinterpret_cast<uint8_t *>(*reinterpret_cast<uint32_t *>(self + 0x64) + 0x87AEu) == 0x63) {
        *reinterpret_cast<uint16_t *>(self + 0x18) = 0xFFFFu;
        r29 |= 1u;
        reinterpret_cast<D7F4Fn>(0x8004D7F4u)(self);
    }
    out->route = 0x8004C898u;
    out->r28 = in->r28;
    out->r29 = r29;
}
}
