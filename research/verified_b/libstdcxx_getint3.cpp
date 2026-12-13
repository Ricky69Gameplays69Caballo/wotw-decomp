// libstdc++ (GCC 2.95) num_get digit readers (the __get_integer loop of 0x800E5EF0 per value type): long (0x800E9274:
// accumulate negatively against INT_MIN / base so the most negative value fits, saturating to INT_MIN / INT_MAX and
// negating unless the input was negative), unsigned short (0x800E98DC: 16-bit accumulation against 0xFFFF / base,
// halfword store, 0xFFFF on overflow) and unsigned long / unsigned int (0x800E9F4C / 0x800EA5A4, identical: against
// 0xFFFFFFFF / base, -1 on overflow, negated when the input carried '-'). Grouping is verified by 0x800DC5E8; a ninth
// (stack) argument is unused.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define DIGITS 0x800FAAE4u

typedef int32_t (*VFn0)(uint32_t self);

extern "C" {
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

enum { LONG, USHORT, ULONG };

static inline int reader(int mode, uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep,
                         uint32_t grouping) {
    uint32_t limit;
    if (mode == LONG)
        limit = (uint32_t)((int32_t)0x80000000 / base);
    else if (mode == USHORT)
        limit = 0xFFFFu / (base & 0xFFFF);
    else
        limit = 0xFFFFFFFFu / (uint32_t)base;
    int grouped = W(grouping) != W(grouping + 4);
    int overflow = 0;
    uint32_t value = 0;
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
            if (mode == LONG ? (int32_t)value < (int32_t)limit : value > limit) {
                overflow = 1;
            } else {
                uint32_t nv;
                if (mode == LONG)
                    nv = (uint32_t)base * value - (uint32_t)d;
                else if (mode == USHORT)
                    nv = ((uint32_t)base * value + (uint32_t)d) & 0xFFFF;
                else
                    nv = (uint32_t)base * value + (uint32_t)d;
                if (value != 0) {
                    int bad = mode == LONG ? !((int32_t)nv < (int32_t)value) : !(nv > value);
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
        if (mode == LONG) {
            if (overflow) {
                W(out) = neg ? 0x80000000u : 0x7FFFFFFFu;
            } else {
                W(out) = value;
                if (!neg)
                    W(out) = -value;
            }
        } else if (mode == USHORT) {
            if (overflow)
                H(out) = 0xFFFF;
            else if (neg)
                H(out) = (uint16_t)-value;
            else
                H(out) = (uint16_t)value;
        } else {
            if (overflow) {
                W(out) = 0xFFFFFFFFu;
            } else {
                W(out) = value;
                if (neg)
                    W(out) = -value;
            }
        }
    }
    int ok = 0;
    if (digits > 0 && !overflow) {
        if (!grouped || func_800DC5E8((uint32_t)groups, (uint32_t)gp, W(grouping), W(grouping + 4)))
            ok = 1;
    }
    return ok;
}

int func_800E9274(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping) {
    return reader(LONG, beg, end, base, out, digits, neg, sep, grouping);
}

int func_800E98DC(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping) {
    return reader(USHORT, beg, end, base, out, digits, neg, sep, grouping);
}

int func_800E9F4C(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping) {
    return reader(ULONG, beg, end, base, out, digits, neg, sep, grouping);
}

int func_800EA5A4(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping) {
    return reader(ULONG, beg, end, base, out, digits, neg, sep, grouping);
}
}
