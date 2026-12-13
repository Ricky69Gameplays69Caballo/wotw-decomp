#include <stdint.h>

extern "C" {
struct CA30Input { uint32_t self; uint32_t base21; uint32_t r28; uint32_t r29; uint32_t stack_word; };
struct CA30Output { uint32_t r28; uint32_t r29; };
typedef int32_t (*RandFn)();

// Float constants are read from the original DOL data: 0x800F4B20 = 30.0f, 0x800F4B4C = 1.5f.
static inline float ConstF32(uint32_t address) {
    return *reinterpret_cast<volatile float *>(address);
}

void Func8004AFACCA30RerollGate(const CA30Input *in, CA30Output *out) {
    uint8_t *self = reinterpret_cast<uint8_t *>(in->self);
    uint32_t r28 = in->r28;
    uint32_t r29 = in->r29;
    const float thirty = ConstF32(0x800F4B20u);
    RandFn next = reinterpret_cast<RandFn>(0x800827ACu);

    uint8_t table_byte = *reinterpret_cast<uint8_t *>(0x8017D03Cu + in->stack_word + 0xBu);
    if (table_byte != 0 && self[0x41] == 0 && *reinterpret_cast<float *>(self + 0x8C) < thirty) {
        int32_t roll = static_cast<int8_t>(next() % 100);
        int32_t global = *reinterpret_cast<volatile int32_t *>(in->base21 - 0x7828u);
        int32_t threshold = self[0x2E2];
        if (global != 0) {
            threshold = static_cast<int32_t>(static_cast<uint32_t>(threshold) >> 1);
        }
        if (threshold > roll) {
            self[0x41] = 1;
            r29 |= 0x400u;
            int32_t offset = next() % 50;
            offset += static_cast<int8_t>(self[0x2E3]);
            float scaled = static_cast<float>(offset) / ConstF32(0x800F4B4Cu);
            float timer = scaled < thirty ? thirty : scaled;
            uint32_t fps = *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
            *reinterpret_cast<float *>(self + 0x14) = timer * (static_cast<float>(fps) / thirty);
        } else {
            self[0x41] = 2;
            uint32_t fps = *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
            *reinterpret_cast<float *>(self + 0x14) = static_cast<float>(fps + fps);
        }
    }

    out->r28 = r28;
    out->r29 = r29;
}
}
