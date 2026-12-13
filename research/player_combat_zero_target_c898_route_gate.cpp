#include <stdint.h>

extern "C" {
struct C898Input { uint32_t self; uint32_t route_flags; };
struct C898Output { uint32_t route; };

void Func8004AFACC898RouteGate(const C898Input *in, C898Output *out) {
    uint32_t route = 0x8004CA24u;
    if ((in->route_flags & 0x80u) != 0) {
        uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
        uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
        if (player[0x87AE] == 0x63) route = 0x8004C8B4u;
    }
    out->route = route;
}
}
