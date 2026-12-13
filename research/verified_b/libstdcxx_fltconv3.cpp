// GNU libstdc++ (GCC 2.95) float conversion 0x800DE25C: digits (values 0..9, count n) and a decimal exponent to an IEEE
// double. Accumulates the digits into a 64-bit mantissa, normalises it with __lshrdi3 / __ashldi3 (0x800871F4 /
// 0x80086BF0), scales by 10^exp10 (0x800DE07C) and packs the result: denormals with the round bit taken as written in
// this libstdc++ (the complement of the bit at the shift position) and round-half-even on the sticky bits, normals
// rounded to 53 bits, overflow to +inf (SDA -0x6800), zero from the constant at 0x800FABC8.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint64_t func_800871F4(uint64_t v, int n);   // __lshrdi3
uint64_t func_80086BF0(uint64_t v, int n);   // __ashldi3
void func_800DE07C(uint32_t m, int32_t e, uint32_t bexp);

static inline double load_double(uint32_t a) {
    union {
        uint64_t u;
        double d;
    } x;
    x.u = ((uint64_t)W(a) << 32) | W(a + 4);
    return x.d;
}

double func_800DE25C(uint32_t p, int32_t n, int32_t exp10) {
    volatile uint32_t m[2];
    if (p == 0)
        return load_double(0x800FABC8u);
    uint32_t end = p + n;
    m[0] = 0;
    m[1] = 0;
    for (; p < end; p++) {
        uint64_t v = ((uint64_t)m[0] << 32) | m[1];
        v = v * 10 + (int64_t)(int8_t)*(volatile uint8_t *)p;
        m[0] = (uint32_t)(v >> 32);
        m[1] = (uint32_t)v;
    }
    if ((m[0] | m[1]) == 0)
        return load_double(0x800FABC8u);
    int32_t bits = m[0] != 0 ? 0x20 : 0;
    static const int steps[5] = {16, 8, 4, 2, 1};
    for (int k = 0; k < 5; k++) {
        int32_t t = bits + steps[k];
        if (func_800871F4(((uint64_t)m[0] << 32) | m[1], t) != 0)
            bits = t;
    }
    if (func_800871F4(((uint64_t)m[0] << 32) | m[1], bits) != 0)
        bits++;
    uint64_t nm = func_80086BF0(((uint64_t)m[0] << 32) | m[1], 0x40 - bits);
    m[0] = (uint32_t)(nm >> 32);
    m[1] = (uint32_t)nm;
    volatile int32_t bexp[1];
    func_800DE07C((uint32_t)m, exp10, (uint32_t)bexp);
    int32_t e = bits + bexp[0];
    uint64_t rem;
    uint32_t round;
    if (e <= -0x3FE) {
        e += 0x3FE;
        if (e < -0x35) {
            m[0] = 0;
            m[1] = 0;
            return load_double((uint32_t)m);
        }
        int32_t sh = 12 - e;
        uint64_t mv = ((uint64_t)m[0] << 32) | m[1];
        if (sh > 0x40) {
            rem = mv;
            m[0] = 0;
            m[1] = 0;
            round = 0;
        } else if (sh == 0x40) {
            rem = mv & 0x7FFFFFFFFFFFFFFFull;
            round = (uint32_t)(mv >> 63);
            m[0] = 0;
            m[1] = 0;
        } else {
            uint64_t mask = func_80086BF0(1, sh) - 2;
            rem = mv & mask;
            round = ((uint32_t)func_800871F4(mv, sh) - 1) & 1;
            uint64_t q = func_800871F4(mv, sh);
            m[0] = (uint32_t)(q >> 32);
            m[1] = (uint32_t)q;
        }
        if (round && ((m[1] & 1) || rem != 0)) {
            uint64_t v = (((uint64_t)m[0] << 32) | m[1]) + 1;
            m[0] = (uint32_t)(v >> 32);
            m[1] = (uint32_t)v;
            if (m[0] == 0x00100000u && m[1] == 0) {
                m[0] = 0x00100000u;
                m[1] = 0;
            }
        }
        return load_double((uint32_t)m);
    }
    uint32_t h = m[0], l = m[1];
    rem = l & 0x3FF;
    uint32_t sh = (h << 22) | (l >> 10);
    h >>= 10;
    m[0] = h;
    m[1] = sh;
    uint32_t lostbit = m[1];
    uint32_t nl = (h << 31) | (sh >> 1);
    uint32_t nh = h >> 1;
    m[0] = nh;
    m[1] = nl;
    if (lostbit & 1) {
        if ((nl & 1) || rem != 0) {
            uint64_t v = (((uint64_t)nh << 32) | nl) + 1;
            nh = (uint32_t)(v >> 32);
            nl = (uint32_t)v;
            m[0] = nh;
            m[1] = nl;
            if (nh >> 21) {
                m[1] = (nh << 31) | (nl >> 1);
                m[0] = nh >> 1;
                e++;
            }
        }
    }
    if (e > 0x400)
        return load_double(0x802613A0u - 0x6800);
    uint32_t hi = (m[0] & 0x800FFFFFu & ~0x00100000u) | ((uint32_t)((e + 0x3FE) & 0x7FF) << 20);
    m[0] = hi;
    return load_double((uint32_t)m);
}
}
