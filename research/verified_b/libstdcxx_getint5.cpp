// libstdc++ (GCC 2.95) num_get digit readers for 64-bit values: unsigned long long (0x800EBB9C: bound
// __udivdi3(~0, base) (0x80087788), positive accumulation, all-ones on overflow, negated when the input carried '-')
// and long long (0x800EC27C: bound __divdi3(INT64_MIN, base) (0x80086C70), negative accumulation, INT64_MIN /
// INT64_MAX on overflow, negated unless the input was negative). Same loop, separators and grouping check (0x800DC5E8)
// as the 32-bit readers.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define DIGITS 0x800FAAE4u

typedef int32_t (*VFn0)(uint32_t self);

extern "C" {
int func_800DC5E8(uint32_t gb, uint32_t ge, uint32_t pb, uint32_t pe);
uint64_t func_80087788(uint64_t a, uint64_t b);   // __udivdi3
int64_t func_80086C70(int64_t a, int64_t b);      // __divdi3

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
}

static inline void store64(uint32_t out, uint64_t v) {
    W(out) = (uint32_t)(v >> 32);
    W(out + 4) = (uint32_t)v;
}

static inline int reader64(int sgn, uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep,
                           uint32_t grouping) {
    int grouped = W(grouping) != W(grouping + 4);
    uint64_t limit = sgn ? (uint64_t)func_80086C70((int64_t)0x8000000000000000ull, (int64_t)base)
                         : func_80087788(0xFFFFFFFFFFFFFFFFull, (uint64_t)(int64_t)base);
    int overflow = 0;
    uint64_t value = 0;
    uint8_t group = 0;
    volatile uint8_t groups[0x40];
    volatile uint8_t *gp = groups;
    for (;;) {
        peek(beg);
        peek(end);
        if (B(beg + 5) == B(end + 5))
            break;
        if (B(beg + 6) == 0)
            load(beg, W(beg));
        int32_t c = (int8_t)B(beg + 4);
        if (grouped && c == sep) {
            *gp++ = group;
            group = 0;
        } else {
            int32_t d = (uint32_t)c <= 0x7F ? B(DIGITS + c) : 0xFF;
            if (d >= base)
                break;
            digits++;
            group++;
            if (sgn ? (int64_t)limit > (int64_t)value : value > limit) {
                overflow = 1;
            } else {
                uint64_t m = value * (uint64_t)(int64_t)base;
                uint64_t nv = sgn ? m - (uint64_t)(uint32_t)d : m + (uint64_t)(uint32_t)d;
                if (value != 0) {
                    int bad = sgn ? !((int64_t)value > (int64_t)nv) : !(nv > value);
                    overflow = overflow != 0 || bad;
                }
                value = nv;
            }
        }
        bump(beg);
        B(beg + 6) = 0;
    }
    if (grouped && gp != groups)
        *gp++ = group;
    if (digits > 0) {
        if (overflow) {
            if (sgn)
                store64(out, neg ? 0x8000000000000000ull : 0x7FFFFFFFFFFFFFFFull);
            else
                store64(out, 0xFFFFFFFFFFFFFFFFull);
        } else {
            store64(out, value);
            if (sgn ? !neg : neg)
                store64(out, -value);
        }
    }
    int ok = 0;
    if (digits > 0 && !overflow) {
        if (!grouped || func_800DC5E8((uint32_t)groups, (uint32_t)gp, W(grouping), W(grouping + 4)))
            ok = 1;
    }
    return ok;
}

int func_800EBB9C(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping) {
    return reader64(0, beg, end, base, out, digits, neg, sep, grouping);
}

int func_800EC27C(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping) {
    return reader64(1, beg, end, base, out, digits, neg, sep, grouping);
}
}
