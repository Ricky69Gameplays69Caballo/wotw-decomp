#include <stdint.h>

extern "C" {
struct C8B4Input { uint32_t self; uint32_t base21; uint32_t r28; uint32_t r29; };
struct C8B4Output { uint32_t r28; uint32_t r29; };
typedef int32_t (*RandFn)();

// Float constants are read from the original DOL data: 0x800F4AE8 = -1.0 (sentinel),
// 0x800F4AD0 = 0.0, 0x800F4B04 = 25.0, 0x800F4B44 = 50.0, 0x800F4AE0 = 1.0,
// 0x800F4B48 = 40.0, 0x800F4B20 = 30.0.
static inline float ConstF32(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}

void Func8004AFACC8B4SentinelTimer(const C8B4Input *in, C8B4Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;
    float timer = *reinterpret_cast<float *>(self + 0x3C);

    if (timer != ConstF32(0x800F4AE8u)) {
        if (timer == ConstF32(0x800F4AD0u)) {
            float y = *reinterpret_cast<float *>(self + 0x94);
            if (y < ConstF32(0x800F4B04u)) {
                r29 |= 0x10u;
            } else if (y < ConstF32(0x800F4B44u)) {
                r29 |= 0x08u;
            }
        } else {
            *reinterpret_cast<float *>(self + 0x3C) = timer - ConstF32(0x800F4AE0u);
        }
    } else {
        RandFn next = reinterpret_cast<RandFn>(0x800827ACu);
        int32_t roll = next() % 100;
        if (static_cast<int8_t>(self[0x2F0]) > static_cast<int8_t>(roll)) {
            uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
            float player_value = *reinterpret_cast<float *>(player + 0xB304);
            float global_value = *reinterpret_cast<float *>(in->base21 - 0x4CFCu);
            if (player_value > global_value) {
                float y = *reinterpret_cast<float *>(self + 0x94);
                if (y < ConstF32(0x800F4B44u)) {
                    int32_t r = next();
                    int32_t v = r % 200;
                    float a = static_cast<float>(v) / ConstF32(0x800F4B48u);
                    uint32_t fps = *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
                    float b = static_cast<float>(fps) / ConstF32(0x800F4B20u);
                    *reinterpret_cast<float *>(self + 0x3C) = a * b;
                }
            }
        }
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
