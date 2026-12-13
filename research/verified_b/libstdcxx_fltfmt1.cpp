// GNU libstdc++ (GCC 2.95) floating-point text formatting helpers (0x800DEB50..0x800DEF40), working from an ecvt / fcvt
// digit string. Flags (ios_base): showpos 0x800, showpoint 0x400, uppercase 0x4000.
// 0x800DEB50 e-format: sign, first digit, optional point, up to prec more digits, then e/E, exponent sign ('+' when
//   decexp > 0 or the value is zero) and at least two exponent digits of decexp-1, assembled backwards in a small stack
//   buffer and appended with strcpy.
// 0x800DECB0 f-format: sign (a negative sign only when a visible digit is non-zero), integer digits (zero-filled),
//   optional point, up to 36 fraction digits (at most 35 / 70 real digits depending on mode), then zero padding.
// 0x800DEE34 inf / nan text: for an infinity (0x800E1B1C) the sign comes from a "< 0" test, for a NaN (0x800E1AE4) from
//   copysign; then the lower / upper case name from the tables at SDA -0x7A28 (inf) / -0x7A20 (nan).
#include <stdint.h>

#define SDAADDR(off) (0x802613A0u - (off))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
char *func_80082AD4(uint32_t dst, uint32_t src);     // strcpy
int func_800E1B1C(double v);                         // isinf
int func_800E1AE4(double v);                         // isnan
double func_800E1B84(double x, double y);            // copysign

static inline double load_double(uint32_t a) {
    union {
        uint64_t u;
        double d;
    } x;
    x.u = ((uint64_t)W(a) << 32) | W(a + 4);
    return x.d;
}

void func_800DEB50(uint32_t buf, uint32_t digits, int32_t decexp, int neg, int zero, uint32_t flags, int32_t prec) {
    if (neg)
        B(buf++) = '-';
    else if (flags & 0x800)
        B(buf++) = '+';
    B(buf++) = B(digits++);
    if (prec != 0 || (flags & 0x400))
        B(buf++) = '.';
    int32_t n = prec - 1;
    if (prec > 0) {
        for (;;) {
            uint8_t c = B(digits);
            if (c == 0)
                break;
            B(buf) = c;
            digits++;
            int32_t was = n;
            buf++;
            n--;
            if (was <= 0)
                break;
        }
    }
    volatile uint8_t tmp[6];
    volatile uint8_t *p = &tmp[5];
    tmp[5] = 0;
    if (!zero) {
        int32_t e = decexp - 1;
        if (e < 0)
            e = -e;
        while (e > 9) {
            *--p = (uint8_t)('0' + e % 10);
            e /= 10;
        }
        *--p = (uint8_t)('0' + e);
    }
    while ((uint32_t)p > (uint32_t)&tmp[3])
        *--p = '0';
    p--;
    *p = (decexp > 0 || zero) ? '+' : '-';
    p--;
    *p = (flags & 0x4000) ? 'E' : 'e';
    func_80082AD4(buf, (uint32_t)p);
}

void func_800DECB0(uint32_t buf, uint32_t digits, int32_t decexp, int neg, int unused, uint32_t flags, int32_t prec,
                   int mode) {
    if (neg && decexp > -prec && B(digits) != 0)
        B(buf++) = '-';
    else if (flags & 0x800)
        B(buf++) = '+';
    int32_t used = 0;
    int32_t maxd = mode ? 0x46 : 0x23;
    int32_t k = decexp;
    do {
        uint8_t c = '0';
        if (k > 0 && B(digits) != 0 && used < maxd) {
            used++;
            c = B(digits++);
        }
        B(buf++) = c;
    } while (--k > 0);
    if ((flags & 0x400) || prec > 0)
        B(buf++) = '.';
    int32_t n = prec > 0x24 ? 0x24 : prec;
    int32_t pad = prec > n ? prec - n : 0;
    for (int32_t i = n - 1; i >= 0; i--) {
        uint8_t c = '0';
        if (++decexp > 0 && B(digits) != 0 && used < maxd) {
            used++;
            c = B(digits++);
        }
        B(buf++) = c;
    }
    for (; pad > 0; pad--)
        B(buf++) = '0';
    B(buf) = 0;
}

void func_800DEE34(uint32_t buf, uint32_t flags, double v) {
    uint32_t names;
    int neg = 0;
    if (func_800E1B1C(v)) {
        names = SDAADDR(0x7A28);
        if (func_800E1B1C(v) && v < load_double(0x800FAF30u))
            neg = 1;
    } else {
        names = SDAADDR(0x7A20);
        if (func_800E1AE4(v) && func_800E1B84(load_double(0x800FAF38u), v) < load_double(0x800FAF30u))
            neg = 1;
    }
    if (neg)
        B(buf++) = '-';
    else if (flags & 0x800)
        B(buf++) = '+';
    func_80082AD4(buf, (flags & 0x4000) ? W(names + 4) : W(names));
}
}
