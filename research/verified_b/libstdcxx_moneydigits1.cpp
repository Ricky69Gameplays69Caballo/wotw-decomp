// libstdc++ (GCC 2.95) money_get digit collector (0x800ECBD4, called from the pattern extractor 0x800D90BC). Works on
// the caller's begin iterator and a local copy of the end; appends to the string held at +4 of the output record.
// Fails (0) at end of input or when the first character is not a digit (ctype mask table at ct +0x14, bit 4).
// Integer part: digits are taken with a post-increment (0x800DC660) and appended; with a grouping string the thousands
// separator closes a group (sizes in a stack buffer). With an empty grouping string *ok is set and the code goes
// straight to the fraction, skipping one character as if it were the decimal point (as linked here); otherwise the
// last group is closed, *ok becomes the __verify_grouping (0x800DC5E8) verdict, and a decimal point starts the
// fraction. Fraction digits are counted (*ok kept only if exactly frac_digits were read); without a fraction,
// frac_digits zeros are appended. Returns 1.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);

extern "C" {
void func_800DC660(uint32_t ret, uint32_t it, int dummy);
void func_800ADEB0(uint32_t self, uint32_t n);
int func_800DC5E8(uint32_t gb, uint32_t ge, uint32_t pb, uint32_t pe);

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

static inline void peek(uint32_t it) {
    uint32_t sb = W(it);
    if (sb != 0 && B(it + 6) == 0)
        load(it, sb);
}

static inline void fill(uint32_t it) {
    if (B(it + 6) == 0)
        load(it, W(it));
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

static inline void push_back(uint32_t s, uint8_t c) {
    uint32_t e = W(s + 4);
    if (e + 1 == W(s + 0xC)) {
        uint32_t sz = e - W(s);
        func_800ADEB0(s, sz + (sz < 1 ? 1 : sz));
    }
    B(W(s + 4) + 1) = 0;
    B(W(s + 4)) = c;
    W(s + 4) = W(s + 4) + 1;
}

static inline int is_digit(uint32_t ct, uint8_t c) {
    return (W(W(ct + 0x14) + c * 4) & 4) != 0;
}

static inline void take_digit(uint32_t beg, uint32_t s) {
    volatile uint32_t t[2];
    uint32_t ti = (uint32_t)t;
    func_800DC660(ti, beg, 0);
    fill(ti);
    push_back(s, B(ti + 4));
}

int func_800ECBD4(uint32_t beg, uint32_t endp, uint32_t outp, uint32_t ct, int32_t dp, int32_t frac, int32_t sep, uint32_t grouping,
                  uint32_t okp) {
    volatile uint32_t e[2];
    e[0] = W(endp);
    e[1] = W(endp + 4);
    uint32_t ei = (uint32_t)e;
    uint32_t s = W(outp + 4);
    if (at_end(beg, ei))
        return 0;
    fill(beg);
    if (!is_digit(ct, B(beg + 4)))
        return 0;
    volatile uint8_t groups[0x40];
    uint32_t gp = W(grouping + 4) != W(grouping) ? (uint32_t)groups : 0;
    int8_t count = 0;
    while (!at_end(beg, ei)) {
        fill(beg);
        uint8_t c = B(beg + 4);
        if (is_digit(ct, c)) {
            count = (int8_t)(count + 1);
            take_digit(beg, s);
        } else if (gp && (int8_t)c == sep) {
            B(gp++) = (uint8_t)count;
            count = 0;
            bump(beg);
        } else {
            break;
        }
    }
    int point;
    if (W(grouping + 4) == W(grouping)) {
        W(okp) = 1;
        point = 1;
    } else {
        if (gp != (uint32_t)groups)
            B(gp++) = (uint8_t)count;
        W(okp) = (uint32_t)func_800DC5E8((uint32_t)groups, gp, W(grouping), W(grouping + 4));
        point = 0;
        if (!at_end(beg, ei)) {
            fill(beg);
            point = (int8_t)B(beg + 4) == dp;
        }
    }
    if (!point) {
        for (int32_t i = 0; i != frac; i++)
            push_back(s, '0');
        return 1;
    }
    bump(beg);
    int32_t n = 0;
    while (!at_end(beg, ei)) {
        fill(beg);
        if (!is_digit(ct, B(beg + 4)))
            break;
        take_digit(beg, s);
        n++;
    }
    W(okp) = W(okp) != 0 ? n == frac : 0;
    return 1;
}
}
