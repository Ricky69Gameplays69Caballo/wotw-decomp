// GNU libstdc++ (GCC 2.95) strftime-style formatter (0x800DFDAC): format(dst, conv, mod, timepunct, tm) writes one
// conversion and returns the new end. tm: sec +0, min +4, hour +8, mday +0xC, mon +0x10, year +0x14, wday +0x18,
// yday +0x1C, isdst +0x20. Name strings in the time facet (SGI strings, 16 bytes each): abbreviated days +0x00, full days
// +0x70, abbreviated months +0xE0, full months +0x1A0, am / pm +0x260, X format +0x280, x format +0x290 (alternate
// +0x2B0), c format +0x2A0 (alternate +0x2C0). Composite conversions (c, x, X, D, R, r, T) walk a format string and
// recurse; numeric ones use sprintf (0x800825F8) with "%.2d"-style formats (alternate '#' drops the leading zero) or the
// integer writer 0x800DD7A8; g / G compute the ISO year through 0x800DFD70; s goes through 0x800E299C. The library's
// own quirks are kept: %C prints mday with the %e format and the week-number tail after g / G is unreachable.
// Temporary format strings (D copies the x format, R / r / T build "%H:%M", "%I:%M:%S %p", "%H:%M:%S") are freed
// through the node allocator / operator delete; their EH cleanup frames are stack-only and unlinked.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define FMT02 0x800FAFD4u
#define FMTALT 0x800FAFDCu
#define FMTSP 0x800FAFE0u

extern "C" {
uint32_t func_80088140(void);                                   // __get_eh_context
int func_800825F8(uint32_t dst, uint32_t fmt, ...);             // sprintf
uint32_t func_800C9264(uint32_t dst, uint32_t src, uint32_t n); // memmove
uint32_t func_800DD7A8(uint32_t dst, uint32_t flags, int32_t v);   // integer writer
int32_t func_800DFD70(int32_t yday, int32_t wday);              // ISO week helper
int32_t func_800E299C(uint32_t tm);                             // mktime
void func_800AD2C4(uint32_t str, uint32_t src);                 // string copy ctor
void func_800ADBC4(uint32_t str, uint32_t cstr, uint32_t alloc);   // string from C string
void func_800C6FC8(uint32_t p);                                 // operator delete
void func_800ACF24(uint32_t p, uint32_t n);                     // node allocator deallocate
uint32_t func_800DFDAC(uint32_t dst, int32_t conv, int32_t mod, uint32_t tp, uint32_t tm);

static inline uint32_t copy_name(uint32_t dst, uint32_t s) {
    uint32_t lo = W(s), hi = W(s + 4);
    if (hi == lo)
        return dst;
    uint32_t n = hi - lo;
    return func_800C9264(dst, lo, n) + n;
}

static inline uint32_t walk(uint32_t dst, uint32_t lo, uint32_t hi, uint32_t tp, uint32_t tm) {
    while (lo != hi) {
        uint8_t c = B(lo);
        if (c == '%') {
            lo++;
            int32_t mod = 0;
            if (B(lo) == '#') {
                mod = '#';
                lo++;
            }
            int32_t conv = (int8_t)B(lo);
            lo++;
            dst = func_800DFDAC(dst, conv, mod, tp, tm);
        } else {
            lo++;
            B(dst) = c;
            dst++;
        }
    }
    return dst;
}

static inline uint32_t walk_temp(uint32_t dst, volatile uint32_t *str, uint32_t tp, uint32_t tm) {
    dst = walk(dst, str[0], str[1], tp, tm);
    uint32_t p = str[0], n = str[3] - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
    return dst;
}

static inline uint32_t two(uint32_t dst, int alt, int32_t v, int32_t test) {
    func_800825F8(dst, alt ? FMTALT : FMT02, v);
    if (test > 9 || !alt)
        return dst + 2;
    return dst + 1;
}

static inline int leap(int32_t y) {
    return (y & 3) == 0 && (y % 100 != 0 || y % 400 == 0);
}

uint32_t func_800DFDAC(uint32_t dst, int32_t conv, int32_t mod, uint32_t tp, uint32_t tm) {
    func_80088140();
    int alt = mod == '#';
    switch (conv) {
    case 'a':
        return copy_name(dst, tp + W(tm + 0x18) * 16);
    case 'A':
        return copy_name(dst, tp + W(tm + 0x18) * 16 + 0x70);
    case 'b':
    case 'h':
        return copy_name(dst, tp + W(tm + 0x10) * 16 + 0xE0);
    case 'B':
        return copy_name(dst, tp + W(tm + 0x10) * 16 + 0x1A0);
    case 'c': {
        uint32_t s = alt ? tp + 0x2C0 : tp + 0x2A0;
        return walk(dst, W(s), W(s + 4), tp, tm);
    }
    case 'C':
    case 'e':
        func_800825F8(dst, FMTSP, W(tm + 0xC));
        return dst + 2;
    case 'd':
        return two(dst, alt, (int32_t)W(tm + 0xC), (int32_t)W(tm + 0xC));
    case 'H':
        return two(dst, alt, (int32_t)W(tm + 8), (int32_t)W(tm + 8));
    case 'I': {
        int32_t h = (int32_t)W(tm + 8);
        int32_t v = h % 12;
        if (h == h / 12 * 12)
            v = 12;
        func_800825F8(dst, alt ? FMTALT : FMT02, v);
        int32_t r = (int32_t)W(tm + 8) % 12;
        if (r == 0 || r > 9 || !alt)
            return dst + 2;
        return dst + 1;
    }
    case 'j':
        return func_800DD7A8(dst, 0, (int32_t)W(tm + 0x1C) + 1);
    case 'm': {
        func_800825F8(dst, alt ? FMTALT : FMT02, W(tm + 0x10) + 1);
        int32_t v = (int32_t)W(tm + 0x10) + 1;
        if (v > 9 || !alt)
            return dst + 2;
        return dst + 1;
    }
    case 'M':
        return two(dst, alt, (int32_t)W(tm + 4), (int32_t)W(tm + 4));
    case 'S':
        return two(dst, alt, (int32_t)W(tm), (int32_t)W(tm));
    case 'k':
        func_800825F8(dst, FMTSP, W(tm + 8));
        return dst + 2;
    case 'l': {
        int32_t h = (int32_t)W(tm + 8);
        func_800825F8(dst, FMTSP, h % 12);
        return dst + 2;
    }
    case 'n':
        B(dst) = '\n';
        return dst + 1;
    case 't':
        B(dst) = '\t';
        return dst + 1;
    case '%':
        B(dst) = (uint8_t)conv;
        return dst + 1;
    case 'p':
        return copy_name(dst, tp + ((int32_t)W(tm + 8) / 12) * 16 + 0x260);
    case 'D': {
        volatile uint32_t str[4];
        func_800AD2C4((uint32_t)str, tp + 0x290);
        return walk_temp(dst, str, tp, tm);
    }
    case 'R': {
        volatile uint32_t str[4];
        uint32_t alloc[2];
        func_800ADBC4((uint32_t)str, 0x800FAFE8u, (uint32_t)alloc);
        return walk_temp(dst, str, tp, tm);
    }
    case 'r': {
        volatile uint32_t str[4];
        uint32_t alloc[2];
        func_800ADBC4((uint32_t)str, 0x800FAFF0u, (uint32_t)alloc);
        return walk_temp(dst, str, tp, tm);
    }
    case 'T': {
        volatile uint32_t str[4];
        uint32_t alloc[2];
        func_800ADBC4((uint32_t)str, 0x800FAFA4u, (uint32_t)alloc);
        return walk_temp(dst, str, tp, tm);
    }
    case 'u':
        return func_800DD7A8(dst, 0, ((int32_t)W(tm + 0x18) + 6) % 7 + 1);
    case 'U':
        return func_800DD7A8(dst, 0, ((int32_t)W(tm + 0x1C) - (int32_t)W(tm + 0x18) + 7) / 7);
    case 'w':
        return func_800DD7A8(dst, 0, (int32_t)W(tm + 0x18));
    case 'W': {
        int32_t wd = (int32_t)W(tm + 0x18);
        int32_t t = wd == 0 ? (int32_t)W(tm + 0x1C) + 1 : (int32_t)W(tm + 0x1C) - (wd - 8);
        return func_800DD7A8(dst, 0, t / 7);
    }
    case 'x': {
        uint32_t s = alt ? tp + 0x2B0 : tp + 0x290;
        return walk(dst, W(s), W(s + 4), tp, tm);
    }
    case 'X':
        return walk(dst, W(tp + 0x280), W(tp + 0x284), tp, tm);
    case 'y': {
        int32_t y = (int32_t)W(tm + 0x14) + 0x76C;
        return func_800DD7A8(dst, 0, y % 100);
    }
    case 'Y':
        return func_800DD7A8(dst, 0, (int32_t)W(tm + 0x14) + 0x76C);
    case 's':
        return func_800DD7A8(dst, 0, func_800E299C(tm));
    case 'g':
    case 'G': {
        int32_t yd = (int32_t)W(tm + 0x1C);
        int32_t wk = func_800DFD70(yd, (int32_t)W(tm + 0x18));
        int32_t yr = (int32_t)W(tm + 0x14);
        int32_t y = yr + 0x76C;
        if (wk < 0) {
            y = yr + 0x76B;
            wk = func_800DFD70((int32_t)W(tm + 0x1C) + 0x16D + leap(y), (int32_t)W(tm + 0x18));
        } else {
            int32_t t = func_800DFD70((int32_t)W(tm + 0x1C) - 0x16D - leap(y), (int32_t)W(tm + 0x18));
            if (t >= 0) {
                wk = t;
                y++;
            }
        }
        if (conv == 'G')
            return func_800DD7A8(dst, 0, y);
        if (conv == 'g')
            return func_800DD7A8(dst, 0, (y % 100 + 100) % 100);
        return func_800DD7A8(dst, 0, wk / 7 + 1);
    }
    case 'z':
        if ((int32_t)W(tm + 0x20) < 0)
            return dst;
        B(dst) = '+';
        func_800825F8(dst + 1, 0x800FAFFCu, 0);
        return dst + 1 + 4;
    default:
        return dst;
    }
}
}
