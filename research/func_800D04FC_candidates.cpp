#include "types.h"

// Convert a signed fixed-point renderer value through the original scale
// lookup table. The table itself is original DOL data at 0x8018F020.
extern "C" __attribute__((section(".text.func_800D04FC")))
float func_800D04FC(s32 value) {
    const volatile float *const table = (const volatile float *)0x8018F020u;

    if (value > 0) {
        const s32 units = value / 1200;
        const s32 within_unit = value - units * 1200;
        const s32 hundredths = within_unit / 100;
        const s32 remainder = value - (value / 100) * 100;
        const float coarse = table[100 + units];
        const float middle = table[112 + hundredths];
        const float fine = table[remainder];
        return fine * (coarse * middle);
    }

    if (value < 0) {
        s32 units = value / 100;
        s32 remainder = value - units * 100;
        if (remainder != 0) {
            remainder += 100;
            --units;
        }
        return table[remainder] * table[124 - units];
    }

    return *(const volatile float *)0x8025ADC8u;
}
