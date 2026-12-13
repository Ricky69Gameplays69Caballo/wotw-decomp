// libstdc++ (GCC 2.95) integer extraction helper (0x800E5EF0) for time_get: read digits of the given base (digit
// values from the table 0x800FAAE4 for 7-bit characters, 0xFF otherwise) from an istreambuf_iterator pair {streambuf*
// +0, char +4, eof +5, valid +6}, counting digits on top of the given count. With a non-empty grouping string the
// thousands separator closes a group (sizes kept in a stack buffer, checked at the end by __verify_grouping
// 0x800DC5E8). The value saturates to 0x7FFFFFFF on overflow (detected by the 0x7FFFFFFF / base bound or a
// non-increasing accumulation) and is negated when asked; returns 1 when digits were read without overflow and the
// grouping is valid. Buffer peeks and advances as in __match_parallel.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define DIGITS 0x800FAAE4u

typedef int32_t (*VFn0)(uint32_t self);

extern "C" {
int func_800DC5E8(uint32_t gb, uint32_t ge, uint32_t pb, uint32_t pe);   // __verify_grouping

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

int func_800E5EF0(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping) {
    int32_t limit = 0x7FFFFFFF / base;
    int grouped = W(grouping) != W(grouping + 4);
    int overflow = 0;
    int32_t value = 0;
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
            if (value > limit) {
                overflow = 1;
            } else {
                int32_t nv = base * value + d;
                if (value != 0)
                    overflow = overflow != 0 || nv <= value;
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
            W(out) = 0x7FFFFFFF;
        } else {
            W(out) = (uint32_t)value;
            if (neg)
                W(out) = (uint32_t)-value;
        }
    }
    int ok = 0;
    if (digits > 0 && !overflow) {
        if (!grouped || func_800DC5E8((uint32_t)groups, (uint32_t)gp, W(grouping), W(grouping + 4)))
            ok = 1;
    }
    return ok;
}
}
