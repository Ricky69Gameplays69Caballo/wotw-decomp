// libstdc++ (GCC 2.95) num_get prefix scan (0x800E885C): widen the atoms "+-0xX" (0x8025AF2C) through the ctype at
// ios +0x3C (vtable +0xC, slot +0x38), consume a sign (negative flag for '-'), then pick the base from the basefield
// (flags & 0x38): octal 8 and decimal 10 directly; hex 16 consuming an optional "0x" / "0X" (a lone '0' sets the
// zero-seen flag); no basefield auto-detects -- '0x' hex, '0' octal (zero seen), else decimal. Returns
// base << 2 | negative << 1 | zero. istreambuf_iterator peeks / advances as in __match_parallel; the peeks right after
// a check of both ends skip the null-buffer test.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);
typedef uint32_t (*WidenFn)(uint32_t self, uint32_t lo, uint32_t hi, uint32_t dst);

extern "C" {

static inline void load(uint32_t it, uint32_t sb) {
    uint32_t g = W(sb);
    int32_t c;
    if ((int32_t)W(g + 4) > 0) {
        c = B(W(g));
    } else {
        uint32_t vt = W(sb + 0xD0);
        c = ((VFn0)W(vt + 0x44))(sb + SH(vt + 0x40));
    }
    B(it + 6) = 1;
    B(it + 4) = (uint8_t)c;
    B(it + 5) = c == -1;
}

static inline void fill(uint32_t it) {
    if (B(it + 6) == 0)
        load(it, W(it));
}

static inline void peek(uint32_t it) {
    uint32_t sb = W(it);
    if (sb != 0 && B(it + 6) == 0)
        load(it, sb);
}

static inline void bump(uint32_t it) {
    uint32_t sb = W(it);
    uint32_t g = W(sb);
    int32_t n = (int32_t)W(g + 4);
    if (n > 0) {
        W(g + 4) = (uint32_t)(n - 1);
        W(g + 0x14) = W(g + 0x14) - 1;
        W(g) = W(g) + 1;
    } else {
        uint32_t vt = W(sb + 0xD0);
        ((VFn0)W(vt + 0x4C))(sb + SH(vt + 0x48));
    }
    B(it + 6) = 0;
}

static inline int at_end(uint32_t beg, uint32_t end) {
    peek(beg);
    peek(end);
    return B(beg + 5) == B(end + 5);
}

uint32_t func_800E885C(uint32_t beg, uint32_t end, uint32_t ios) {
    volatile uint8_t a[8];
    uint32_t ct = W(ios + 0x3C);
    uint32_t vt = W(ct + 0xC);
    ((WidenFn)W(vt + 0x3C))(ct + SH(vt + 0x38), 0x8025AF2Cu, 0x8025AF31u, (uint32_t)a);
    uint32_t neg = 0, zero = 0, base;
    fill(beg);
    uint8_t c = B(beg + 4);
    if (c == a[1]) {
        neg = 1;
        bump(beg);
    } else if ((int8_t)c == (int8_t)a[0]) {
        bump(beg);
    }
    uint32_t bf = W(ios) & 0x38;
    if (bf == 0x10) {
        base = 16;
        if (!at_end(beg, end)) {
            fill(beg);
            if (B(beg + 4) == a[2]) {
                bump(beg);
                if (at_end(beg, end)) {
                    zero = 1;
                } else {
                    fill(beg);
                    if (B(beg + 4) == a[3]) {
                        bump(beg);
                    } else {
                        fill(beg);
                        if (B(beg + 4) == a[4])
                            bump(beg);
                        else
                            zero = 1;
                    }
                }
            }
        }
    } else if (bf == 0x20) {
        base = 8;
    } else if (bf == 8) {
        base = 10;
    } else {
        base = 10;
        if (!at_end(beg, end)) {
            fill(beg);
            if (B(beg + 4) == a[2]) {
                bump(beg);
                base = 8;
                zero = 1;
                if (!at_end(beg, end)) {
                    fill(beg);
                    int x = B(beg + 4) == a[3];
                    if (!x) {
                        fill(beg);
                        x = B(beg + 4) == a[4];
                    }
                    if (x) {
                        bump(beg);
                        base = 16;
                        zero = 0;
                    }
                }
            }
        }
    }
    return base << 2 | neg << 1 | zero;
}
}
