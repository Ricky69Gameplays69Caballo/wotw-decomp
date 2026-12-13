#include <stdint.h>

extern "C" {
struct D378Input { uint32_t self; uint32_t base21; uint32_t stack; uint32_t r14; uint32_t r28; uint32_t r29; };
struct D378Output { uint32_t r28; uint32_t r29; uint32_t f31_bits; uint32_t f30_bits; };
typedef float (*VectorMagnitudeFn)(void *vector);
typedef int32_t (*CarriedWeaponFn)(void *player_object);

// Float constants are read from the original DOL data: 0x800F4B5C, 0x800F4B3C, 0x800F4B40, 0x800F4B60.
static inline float ConstF32(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}

static inline uint32_t FloatBits(float value) {
    union { float f; uint32_t u; } bits;
    bits.f = value;
    return bits.u;
}

void Func8004AFACD378MagnitudeOperands(const D378Input *in, D378Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;

    uint16_t *global_halfword = reinterpret_cast<uint16_t *>(in->base21 - 0x78C4u);
    *global_halfword = static_cast<uint16_t>(*global_halfword & 0xFEFFu);

    VectorMagnitudeFn magnitude = reinterpret_cast<VectorMagnitudeFn>(0x800037C0u);
    float f31 = magnitude(reinterpret_cast<void *>(in->stack + 8u));
    float f30 = ConstF32(0x800F4B5Cu);

    if (in->r14 != 0 && *reinterpret_cast<int32_t *>(in->stack + 0x74u) != 0) {
        uint8_t *player = *reinterpret_cast<uint8_t **>(self + 0x64);
        float player_value = *reinterpret_cast<float *>(player + 0xAFD0u);
        float global_value = *reinterpret_cast<float *>(in->base21 - 0x5030u);
        f31 = f31 - player_value;
        f31 = f31 - global_value;
        CarriedWeaponFn carried = reinterpret_cast<CarriedWeaponFn>(0x800457A4u);
        if (carried(player + 0x8770u) == 0) {
            f30 = ConstF32(0x800F4B3Cu);
        } else if (*reinterpret_cast<int32_t *>(in->stack + 0x78u) != 0) {
            f30 = ConstF32(0x800F4B40u);
        } else {
            f30 = ConstF32(0x800F4B60u);
        }
    }

    out->r28 = r28;
    out->r29 = r29;
    out->f31_bits = FloatBits(f31);
    out->f30_bits = FloatBits(f30);
}
}
