#include <stdint.h>

extern "C" {
struct CD38Input { uint32_t self; uint32_t base21; uint32_t r28; uint32_t r29; };
struct CD38Output { uint32_t r28; uint32_t r29; };
typedef int32_t (*CarriedWeaponFn)(void *player_object);
typedef int32_t (*RandomNumberFn)(int32_t low, int32_t high);

// Float constants are read from the original DOL data: 0x800F4B50 = 70.0f, 0x800F4B44 = 50.0f,
// 0x800F4B04 = 25.0f.
static inline float ConstF32(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}

void Func8004AFACCD38ActionFlags(const CD38Input *in, CD38Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
    if (*reinterpret_cast<float *>(player + 0x87D4) < ConstF32(0x800F4B50u) &&
        *reinterpret_cast<int32_t *>(player + 0x87D8) == 0 &&
        player[0x87AD] == 0 &&
        player[0xB36C] != 2 &&
        *reinterpret_cast<float *>(self + 0x90) > ConstF32(0x800F4B44u) &&
        *reinterpret_cast<float *>(player + 0x87E0) > ConstF32(0x800F4B04u)) {
        CarriedWeaponFn carried = reinterpret_cast<CarriedWeaponFn>(0x800457A4u);
        if (carried(reinterpret_cast<void *>(in->base21 - 0x7890u)) == 0) {
            RandomNumberFn random_number = reinterpret_cast<RandomNumberFn>(0x80004C18u);
            if (random_number(0, 1000) <= 3 &&
                (*reinterpret_cast<uint32_t *>(player + 0x8738) & 0x10u) == 0) {
                r29 |= 0x00010000u;
            }
        }
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
