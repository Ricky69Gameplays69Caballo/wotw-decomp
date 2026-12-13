// Behavioral reconstruction for GTJE5L revision 0. Not instruction-matched.
// Original addresses and verification procedure: research/RNG.md.
// Explicit legacy symbols let the harness use the original call interface.
#include "types.h"

extern u32 lbl_80192480[624]; // MT state, in .bss
extern s32 lbl_800FB5C0;      // current index; initially 625
extern u32 lbl_800FB5C4[2];   // {0, 0x9908b0df}

extern "C" void DUN_sgenrand__FUi(u32 seed) {
    lbl_80192480[0] = seed;
    for (lbl_800FB5C0 = 1; lbl_800FB5C0 < 624; ++lbl_800FB5C0) {
        lbl_80192480[lbl_800FB5C0] =
            69069U * lbl_80192480[lbl_800FB5C0 - 1];
    }
}

extern "C" u32 func_800049D4() {
    if (lbl_800FB5C0 >= 624) {
        if (lbl_800FB5C0 == 625) {
            DUN_sgenrand__FUi(4357);
        }
        u32 i;
        for (i = 0; i < 227; ++i) {
            u32 y = (lbl_80192480[i] & 0x80000000U) |
                    (lbl_80192480[i + 1] & 0x7fffffffU);
            lbl_80192480[i] = lbl_80192480[i + 397] ^ (y >> 1) ^
                             lbl_800FB5C4[y & 1];
        }
        for (; i < 623; ++i) {
            u32 y = (lbl_80192480[i] & 0x80000000U) |
                    (lbl_80192480[i + 1] & 0x7fffffffU);
            lbl_80192480[i] = lbl_80192480[i - 227] ^ (y >> 1) ^
                             lbl_800FB5C4[y & 1];
        }
        u32 y = (lbl_80192480[623] & 0x80000000U) |
                (lbl_80192480[0] & 0x7fffffffU);
        lbl_80192480[623] = lbl_80192480[396] ^ (y >> 1) ^
                           lbl_800FB5C4[y & 1];
        lbl_800FB5C0 = 0;
    }
    u32 y = lbl_80192480[lbl_800FB5C0++];
    y ^= y >> 11;
    y ^= (y << 7) & 0x9d2c5680U;
    y ^= (y << 15) & 0xefc60000U;
    y ^= y >> 18;
    // This game truncates the result of the older MT generator to 15 bits.
    return y & 0x7fffU;
}

extern "C" float DUN_frand__Fv() {
    return (float)func_800049D4() / 32767.0f;
}

extern "C" u32 func_80004BBC() {
    return func_800049D4() & 0xffU;
}

extern "C" float func_80004BE0() {
    // The sign consumes its own draw, before the magnitude draw.
    u32 sign = func_80004BBC();
    float magnitude = DUN_frand__Fv();
    return (sign & 0x80U) ? -magnitude : magnitude;
}

extern "C" s32 DUN_RandomNumber__Fii(s32 first, s32 second) {
    // Preserve PPC's wrapping subtract, signed absolute-difference branch,
    // float rounding, and unsigned conversion. The original does not reorder
    // reversed bounds: it always adds its offset to the first argument.
    s32 delta = (s32)((u32)second - (u32)first);
    u32 distance = delta < 0 ? (u32)first - (u32)second : (u32)delta;
    float rounded = (float)(s32)distance;
    u32 converted;
    if ((double)rounded >= 2147483648.0) {
        converted = (u32)(s32)((double)rounded - 2147483648.0) ^ 0x80000000U;
    } else {
        converted = (u32)(s32)rounded;
    }
    u32 width = converted + 1U;
    if (width == 0) {
        return 0; // no draw consumed
    }
    return (s32)((u32)first + func_800049D4() % width);
}
