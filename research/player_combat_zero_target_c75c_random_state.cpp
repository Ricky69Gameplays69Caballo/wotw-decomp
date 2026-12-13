#include <stdint.h>

extern "C" {
struct C75CInput { uint32_t self; int32_t object_index; };
struct C75COutput { uint32_t route; uint32_t state; uint32_t timer_bits; };
typedef int32_t (*RandFn)();
typedef int32_t (*BombFn)(void *, void *);

void Func8004AFACC75CRandomState(const C75CInput *in, C75COutput *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    RandFn next = reinterpret_cast<RandFn>(0x800827ACu);
    int32_t roll_a = static_cast<int8_t>(next() % 100);
    int32_t roll_b = static_cast<int8_t>(next() % 100);
    uint8_t *game = *reinterpret_cast<uint8_t **>(0x801A5B44u);
    uint8_t *env = *reinterpret_cast<uint8_t **>(game + 0x2D87Cu);
    uint8_t *object = env + 0x22AC + in->object_index * 0x1BB0;
    BombFn is_bomb = reinterpret_cast<BombFn>(0x80031F18u);
    uint32_t state = 2;
    if (is_bomb(env, object) == 0) {
        if (roll_a < static_cast<int8_t>(self[0x2F1])) {
            state = static_cast<int8_t>(self[0x2E5]) <= roll_b ? 3u : 2u;
        } else if (static_cast<int8_t>(self[0x2E6]) > roll_b) {
            state = 1;
            uint32_t fps = *reinterpret_cast<uint32_t *>(0x800FC960u);
            *reinterpret_cast<float *>(self + 0x14) = static_cast<float>(fps);
        } else {
            state = 3;
        }
    }
    self[0x40] = static_cast<uint8_t>(state);
    out->route = 0x8004C858u;
    out->state = state;
    out->timer_bits = *reinterpret_cast<uint32_t *>(self + 0x14);
}
}
