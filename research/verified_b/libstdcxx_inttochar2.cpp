// libstdc++ (GCC 2.95) __int_to_char for long (0x800E6CAC): write the digits of v backwards ending at buf_end and
// return the first character. Zero is "0" (with '+' when showpos without a base flag); octal (basefield 0x20) and hex
// (0x10, digits from 0x800FAB80, or 0x800FAB94 with uppercase 0x4000; 'x' / 'X' at +0x10) treat the value as unsigned and
// add the "0" / "0x" prefix with showbase (0x200); decimal goes through the 64-bit __moddi3 / __divdi3 helpers
// (0x80087234 / 0x80086C70) on the sign-extended value and prefixes '-' or, with showpos (0x800), '+'.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))

extern "C" {
int64_t func_80087234(int64_t a, int64_t b);   // __moddi3
int64_t func_80086C70(int64_t a, int64_t b);   // __divdi3

uint32_t func_800E6CAC(uint32_t p, uint32_t flags, int32_t v) {
    if (v == 0) {
        B(--p) = '0';
        if ((flags & 0x830) == 0x800)
            B(--p) = '+';
        return p;
    }
    uint32_t base = flags & 0x38;
    if (base == 0x20) {
        uint32_t u = (uint32_t)v;
        while (u) {
            B(--p) = (uint8_t)('0' + (u & 7));
            u >>= 3;
        }
        if (flags & 0x200)
            B(--p) = '0';
        return p;
    }
    if (base == 0x10) {
        uint32_t tab = (flags & 0x4000) ? 0x800FAB94u : 0x800FAB80u;
        uint32_t u = (uint32_t)v;
        while (u) {
            B(--p) = B(tab + (u & 0xF));
            u >>= 4;
        }
        if (flags & 0x200) {
            B(--p) = B(tab + 0x10);
            B(--p) = '0';
        }
        return p;
    }
    int64_t x = v;
    int neg = v < 0;
    if (neg)
        x = -x;
    while (x != 0) {
        B(--p) = (uint8_t)('0' + (uint32_t)func_80087234(x, 10));
        x = func_80086C70(x, 10);
    }
    if (neg)
        B(--p) = '-';
    else if (flags & 0x800)
        B(--p) = '+';
    return p;
}
}
