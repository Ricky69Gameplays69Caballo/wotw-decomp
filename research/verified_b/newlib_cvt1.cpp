// fcvt / ecvt-style digit generators (0x800E24BC / 0x800E259C): format the value with the internal converter
// 0x80082F68 ('f' fixed, or 'e' when |v| is small enough for the fixed form to lose it -- bounds at 0x800FB4B8 /
// 0x800FB4C0; ecvt always 'e') into a stack buffer, report the sign from its first character, and copy the digits
// (without the point, whose position goes to *decpt) into buf, defaulting to the static buffers 0x80246670 / 0x802466B0.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80082F68(int32_t ndigit, double v, int mode, int flag, uint32_t out);   // internal float converter

static inline double load_double(uint32_t a) {
    union {
        uint64_t u;
        double d;
    } x;
    x.u = ((uint64_t)W(a) << 32) | W(a + 4);
    return x.d;
}

static inline uint32_t digits_out(uint32_t p, volatile uint8_t *tmp, uint32_t decpt, uint32_t sign, uint32_t buf) {
    W(sign) = tmp[0] == '-' ? 1 : 0;
    uint32_t start = buf;
    uint8_t c = B(p);
    if (c != 0) {
        int32_t n = (int32_t)(buf - start);
        do {
            if (c == '.') {
                W(decpt) = (uint32_t)n;
            } else {
                B(buf++) = c;
                n++;
            }
            c = B(++p);
        } while (c != 0);
    }
    B(buf) = 0;
    return start;
}

uint32_t func_800E24BC(int32_t ndigit, double v, uint32_t decpt, uint32_t sign, uint32_t buf) {   // fcvt
    if (buf == 0)
        buf = 0x80246670u;
    volatile uint8_t tmp[0x10];
    uint32_t p;
    if (v < load_double(0x800FB4B8u) && v > load_double(0x800FB4C0u))
        p = func_80082F68(ndigit, v, 'e', 1, (uint32_t)tmp);
    else
        p = func_80082F68(ndigit, v, 'f', 1, (uint32_t)tmp);
    return digits_out(p, tmp, decpt, sign, buf);
}

uint32_t func_800E259C(int32_t ndigit, double v, uint32_t decpt, uint32_t sign, uint32_t buf) {   // ecvt
    if (buf == 0)
        buf = 0x802466B0u;
    volatile uint8_t tmp[0x10];
    uint32_t p = func_80082F68(ndigit, v, 'e', 1, (uint32_t)tmp);
    return digits_out(p, tmp, decpt, sign, buf);
}
}
