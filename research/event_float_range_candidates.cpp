#include <stdint.h>

extern "C" uint32_t func_800BFEB8(void);

static uint32_t float_to_unsigned_scaled(float value) {
    if (value >= 2147483648.0f) {
        const int32_t upper = static_cast<int32_t>(value - 2147483648.0f);
        return static_cast<uint32_t>(upper) ^ 0x80000000u;
    }
    return static_cast<uint32_t>(static_cast<int32_t>(value));
}

extern "C" float func_800BEC64(float minimum, float maximum) {
    const uint32_t low = float_to_unsigned_scaled(minimum * 1000.0f);
    const uint32_t high = float_to_unsigned_scaled(maximum * 1000.0f);
    const uint32_t range = high - (low - 1u);
    const uint32_t selected = low + func_800BFEB8() % range;
    __asm__ volatile("mr 3, %0" : : "r"(selected) : "r3");
    return static_cast<float>(selected) / 1000.0f;
}
