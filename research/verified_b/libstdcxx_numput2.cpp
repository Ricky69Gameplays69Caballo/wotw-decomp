// libstdc++ (GCC 2.95) num_put helpers. 0x800E77E8 finishes an integer insertion: with a non-empty grouping string
// (ios +0x44 / +0x48) it copies the digits to a stack buffer and inserts thousands separators (numpunct at ios +0x40,
// thousands_sep through its vtable +0xC slot +0x18) with 0x800DD804, keeping a "0x" (2) or "0" (1) prefix under showbase
// for hex / octal; then it takes and clears the field width (ios +0x18) and pads / writes through 0x800E6E8C with '+' /
// '-' as the sign characters. 0x800E7920 is __int_to_char for unsigned long (like 0x800E6CAC with a 32-bit unsigned
// decimal loop and no sign); 0x800E7A68 is std::find for a char range (SGI four-way unrolled).
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);

extern "C" {
uint32_t func_800C9264(uint32_t dst, uint32_t src, uint32_t n);   // memmove
int32_t func_800DD804(uint32_t lo, uint32_t hi, uint32_t grouping, int32_t sep, int32_t plus, int32_t minus, int32_t prefix);
void func_800E6E8C(uint32_t ret, uint32_t str, int32_t n, uint32_t s, uint32_t flags, uint32_t width, int32_t fill, int32_t plus,
                   int32_t minus);

uint32_t func_800E77E8(uint32_t ret, uint32_t lo, uint32_t hi, uint32_t sp, uint32_t ios, uint32_t flags, int32_t fill) {
    uint32_t grouping = ios + 0x44;
    uint32_t np = W(ios + 0x40);
    uint32_t s0 = W(sp), s1 = W(sp + 4);
    int32_t len = (int32_t)(hi - lo);
    volatile uint8_t buf[0x40];
    if (W(ios + 0x44) != W(grouping + 4)) {
        int32_t prefix;
        if (flags & 0x200) {
            uint32_t base = flags & 0x38;
            prefix = base == 0x10 ? 2 : base == 0x20 ? 1 : 0;
        } else {
            prefix = 0;
        }
        if (hi != lo)
            func_800C9264((uint32_t)buf, lo, hi - lo);
        lo = (uint32_t)buf;
        hi = lo + len;
        uint32_t vt = W(np + 0xC);
        int32_t sep = (int8_t)((VFn0)W(vt + 0x1C))(np + SH(vt + 0x18));
        len = func_800DD804(lo, hi, grouping, sep, '+', '-', prefix);
    }
    uint32_t width = W(ios + 0x18);
    W(ios + 0x18) = 0;
    volatile uint32_t s[2];
    s[0] = s0;
    s[1] = s1;
    func_800E6E8C(ret, lo, len, (uint32_t)s, flags, width, fill, '+', '-');
    return ret;
}

uint32_t func_800E7920(uint32_t p, uint32_t flags, uint32_t v) {
    if (v == 0) {
        B(--p) = '0';
        if ((flags & 0x830) == 0x800)
            B(--p) = '+';
        return p;
    }
    uint32_t base = flags & 0x38;
    if (base == 0x10) {
        uint32_t tab = (flags & 0x4000) ? 0x800FAB94u : 0x800FAB80u;
        while (v) {
            B(--p) = B(tab + (v & 0xF));
            v >>= 4;
        }
        if (flags & 0x200) {
            B(--p) = B(tab + 0x10);
            B(--p) = '0';
        }
        return p;
    }
    if (base == 0x20) {
        while (v) {
            B(--p) = (uint8_t)('0' + (v & 7));
            v >>= 3;
        }
        if (flags & 0x200)
            B(--p) = '0';
        return p;
    }
    do {
        B(--p) = (uint8_t)('0' + v % 10);
        v /= 10;
    } while (v);
    return p;
}

uint32_t func_800E7A68(uint32_t first, uint32_t last, uint32_t val) {
    int8_t c = (int8_t)B(val);
    for (int32_t n = (int32_t)(last - first) >> 2; n > 0; n--) {
        if ((int8_t)B(first) == c)
            return first;
        if ((int8_t)B(++first) == c)
            return first;
        if ((int8_t)B(++first) == c)
            return first;
        if ((int8_t)B(++first) == c)
            return first;
        first++;
    }
    switch ((int32_t)(last - first)) {
    case 3:
        if (B(first) == B(val))
            return first;
        first++;
    case 2:
        if (B(first) == B(val))
            return first;
        first++;
    case 1:
        if (B(first) == B(val))
            return first;
    default:
        break;
    }
    return last;
}
}
