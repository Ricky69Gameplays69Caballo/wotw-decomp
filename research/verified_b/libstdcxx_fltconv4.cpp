// GNU libstdc++ (GCC 2.95) string-to-floating parsers 0x800DE66C (double: 17 significant digits, exponent window
// -340..308) and 0x800DE888 (long double variant: 34 digits, window -358..308, clamping an infinite result to the
// constant at 0x800F72D0). Leading blanks are skipped with the classic locale's ctype<char> (mask 8), an optional sign,
// digits with leading zeros dropped and a single '.', then an optional exponent ('e' / 'E', sign or blank, at most
// three digits are accumulated); the digits go to 0x800DE25C. No digits gives +0 (sign ignored).
#include <stdint.h>

#define SDAADDR(off) (0x802613A0u - (off))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_800D4230(void);                          // locale::classic()
uint32_t func_800D41D4(uint32_t loc, uint32_t id);     // use_facet
double func_800DE25C(uint32_t p, int32_t n, int32_t exp10);

static inline double load_double(uint32_t a) {
    union {
        uint64_t u;
        double d;
    } x;
    x.u = ((uint64_t)W(a) << 32) | W(a + 4);
    return x.d;
}

static inline double parse(uint32_t s, volatile uint8_t *buf, uint32_t limit, uint32_t zero, int32_t ewin,
                           uint32_t ewidth, int32_t zero_below, int ld) {
    uint32_t ct = func_800D41D4(func_800D4230(), SDAADDR(0x7A58));
    uint32_t tab = W(ct + 0x14);
    volatile uint8_t *str = (volatile uint8_t *)s;
    int32_t c;
    do {
        c = (int8_t)*str++;
    } while (W(tab + ((uint32_t)(c << 2) & 0x3FC)) & 8);
    int neg = 0;
    if (c == '+') {
        c = (int8_t)*str++;
    } else if (c == '-') {
        c = (int8_t)*str++;
        neg = 1;
    }
    volatile uint8_t *w = buf;
    int dot = 0;
    int32_t exp10 = 0;
    int32_t d;
    for (;;) {
        d = c - '0';
        if ((uint32_t)d <= 9) {
            if ((uint32_t)w == limit) {
                exp10 += dot ^ 1;
            } else {
                if (d != 0 || w != buf)
                    *w++ = (uint8_t)d;
                exp10 -= dot;
            }
        } else if (d == -2 && !dot) {
            dot = 1;
        } else {
            break;
        }
        c = (int8_t)*str++;
    }
    if (w == buf)
        return load_double(zero);
    if (d == 0x35 || d == 0x15) {
        c = (int8_t)*str++;
        int eneg = 0;
        int32_t ev = 0;
        if (c == '+' || c == ' ') {
            c = (int8_t)*str++;
        } else if (c == '-') {
            c = (int8_t)*str++;
            eneg = 1;
        }
        d = c - '0';
        if ((uint32_t)d <= 9) {
            do {
                if (ev > 0x154)
                    break;
                ev = ev * 10 + d;
                c = (int8_t)*str++;
                d = c - '0';
            } while ((uint32_t)d <= 9);
            if (eneg)
                ev = -ev;
            if ((uint32_t)(ev + ewin) > ewidth)
                exp10 = ev;
            else
                exp10 += ev;
        }
    }
    double r;
    if (exp10 < zero_below) {
        r = load_double(zero);
    } else if (exp10 > 0x134) {
        r = ld ? load_double(0x800F72D0u) : load_double(SDAADDR(0x6800));
    } else {
        r = func_800DE25C((uint32_t)buf, (int32_t)((uint32_t)w - (uint32_t)buf), exp10);
        if (ld && r == load_double(SDAADDR(0x6800)))
            r = load_double(0x800F72D0u);
    }
    if (neg)
        r = -r;
    return r;
}

double func_800DE66C(uint32_t s) {
    uint8_t buf[0x14];
    return parse(s, buf, (uint32_t)buf + 0x11, 0x800FABD0u, 0x154, 0x2A8, -0x154, 0);
}

double func_800DE888(uint32_t s) {
    uint8_t buf[0x24];
    return parse(s, buf, (uint32_t)buf + 0x22, 0x800FABD8u, 0x165, 0x299, -0x166, 1);
}
}
