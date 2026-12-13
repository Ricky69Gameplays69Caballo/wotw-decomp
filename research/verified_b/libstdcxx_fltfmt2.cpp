// GNU libstdc++ (GCC 2.95) double-to-text (0x800DEF40): picks fcvt (fixed, flags & 0xC0 == 0x40, at most 36 digits) or
// ecvt (scientific: prec + 1 digits, general: prec digits, at most 35) into a stack buffer through 0x800E24BC /
// 0x800E259C, sends non-finite values to the nan / inf formatter, then lays the digits out with the f-format
// (0x800DECB0) or e-format (0x800DEB50) builder -- general format picks e-format for decimal exponents below -3 or
// above the precision, defaults the precision to 6 (1 with showpoint), and drops trailing zeros unless showpoint.
// Returns the end of the text. 0x800DF1C8 is the long double twin (zero constant 0x800FAF48, builders in mode 1).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))

extern "C" {
uint32_t func_800E24BC(int32_t n, double v, int32_t *decexp, int32_t *neg, uint32_t buf);   // fcvt
uint32_t func_800E259C(int32_t n, double v, int32_t *decexp, int32_t *neg, uint32_t buf);   // ecvt
int func_800E1B60(double v);                                                                // isfinite
void func_800DEE34(uint32_t buf, uint32_t flags, double v);
void func_800DECB0(uint32_t buf, uint32_t digits, int32_t decexp, int neg, int one, uint32_t flags, int32_t prec,
                   int mode);
void func_800DEB50(uint32_t buf, uint32_t digits, int32_t decexp, int neg, int zero, uint32_t flags, int32_t prec,
                   int mode);
uint32_t func_80082B58(uint32_t s);                                                         // strlen

static inline double load_double(uint32_t a) {
    union {
        uint64_t u;
        double d;
    } x;
    x.u = ((uint64_t)W(a) << 32) | W(a + 4);
    return x.d;
}

static inline uint32_t format(uint32_t buf, uint32_t flags, int32_t prec, double v, uint32_t zeroc, int mode) {
    uint8_t dbuf[0x58];
    int32_t decexp, neg;
    uint32_t digits;
    uint32_t fmt = flags & 0xC0;
    if (fmt == 0x40) {
        digits = func_800E24BC(prec > 0x24 ? 0x24 : prec, v, &decexp, &neg, (uint32_t)dbuf);
    } else if (fmt == 0x80) {
        int32_t p = prec + 1;
        digits = func_800E259C(p > 0x23 ? 0x23 : p, v, &decexp, &neg, (uint32_t)dbuf);
    } else {
        digits = func_800E259C(prec > 0x23 ? 0x23 : prec, v, &decexp, &neg, (uint32_t)dbuf);
    }
    int32_t de = decexp, ng = neg, pr = prec;
    if (!func_800E1B60(v)) {
        func_800DEE34(buf, flags, v);
    } else if ((flags & 0xC0) == 0x40) {
        func_800DECB0(buf, digits, de, ng, 1, flags, pr, mode);
    } else if ((flags & 0xC0) == 0x80) {
        func_800DEB50(buf, digits, de, ng, v == load_double(zeroc), flags, pr, mode);
    } else {
        if ((flags & 0x400) || pr > 0) {
            if (pr == 0)
                pr = 1;
        } else {
            pr = 6;
        }
        if (v == load_double(zeroc))
            de = 1;
        int32_t n = pr;
        if (!(flags & 0x400)) {
            uint32_t len = func_80082B58(digits);
            if (len < (uint32_t)pr)
                n = (int32_t)len;
            while (n > 0 && B(digits + n - 1) == '0')
                n--;
        }
        if (de < -3 || de > pr)
            func_800DEB50(buf, digits, de, ng, v == load_double(zeroc), flags, n - 1, mode);
        else
            func_800DECB0(buf, digits, de, ng, 1, flags, n - de, mode);
    }
    return buf + func_80082B58(buf);
}

uint32_t func_800DEF40(uint32_t buf, uint32_t flags, int32_t prec, double v) {
    return format(buf, flags, prec, v, 0x800FAF40u, 0);
}

uint32_t func_800DF1C8(uint32_t buf, uint32_t flags, int32_t prec, double v) {
    return format(buf, flags, prec, v, 0x800FAF48u, 1);
}
}
