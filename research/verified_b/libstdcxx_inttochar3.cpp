// libstdc++ (GCC 2.95) __int_to_char for long long (0x800E8538) and unsigned long long (0x800E86EC): same rules as
// 0x800E6CAC on 64-bit values -- "0" (+ with plain showpos) for zero, unsigned octal / hex (tables 0x800FAB80 /
// 0x800FAB94, 'x' / 'X' at +0x10) with the showbase prefix, decimal through __moddi3 / __divdi3 (0x80087234 /
// 0x80086C70) with '-' / '+' for the signed one, or __umoddi3 / __udivdi3 (0x80087C6C / 0x80087788) with no sign.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))

extern "C" {
int64_t func_80087234(int64_t a, int64_t b);     // __moddi3
int64_t func_80086C70(int64_t a, int64_t b);     // __divdi3
uint64_t func_80087C6C(uint64_t a, uint64_t b);  // __umoddi3
uint64_t func_80087788(uint64_t a, uint64_t b);  // __udivdi3

static inline int base_digits(uint32_t *pp, uint32_t flags, uint64_t u) {
    uint32_t p = *pp;
    uint32_t base = flags & 0x38;
    if (base == 0x20) {
        while (u) {
            B(--p) = (uint8_t)('0' + (uint32_t)(u & 7));
            u >>= 3;
        }
        if (flags & 0x200)
            B(--p) = '0';
    } else if (base == 0x10) {
        uint32_t tab = (flags & 0x4000) ? 0x800FAB94u : 0x800FAB80u;
        while (u) {
            B(--p) = B(tab + (uint32_t)(u & 0xF));
            u >>= 4;
        }
        if (flags & 0x200) {
            B(--p) = B(tab + 0x10);
            B(--p) = '0';
        }
    } else {
        return 0;
    }
    *pp = p;
    return 1;
}

uint32_t func_800E8538(uint32_t p, uint32_t flags, int64_t v) {
    if (v == 0) {
        B(--p) = '0';
        if ((flags & 0x830) == 0x800)
            B(--p) = '+';
        return p;
    }
    if (base_digits(&p, flags, (uint64_t)v))
        return p;
    int neg = v < 0;
    int64_t x = neg ? -v : v;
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

uint32_t func_800E86EC(uint32_t p, uint32_t flags, uint64_t v) {
    if (v == 0) {
        B(--p) = '0';
        if ((flags & 0x830) == 0x800)
            B(--p) = '+';
        return p;
    }
    if (base_digits(&p, flags, v))
        return p;
    while (v != 0) {
        B(--p) = (uint8_t)('0' + (uint32_t)func_80087C6C(v, 10));
        v = func_80087788(v, 10);
    }
    return p;
}
}
