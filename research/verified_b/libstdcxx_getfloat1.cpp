// libstdc++ (GCC 2.95) num_get float-text collectors, appending to an SGI string {begin +0, end +4, ?, eos +0xC} with
// push_back (growing through reserve 0x800ADEB0 to size + max(size, 1)). 0x800EABFC: on local iterator copies, consume
// a leading plus (dropped) or minus (appended as '-'); returns the advanced begin. 0x800EAEE0: collect decimal digits,
// treating the thousands separator as a group break (sizes in a stack buffer, the last group always closed), store the
// __verify_grouping (0x800DC5E8) verdict in *ok and return whether any digit was taken. 0x800EB1F8: collect plain
// decimal digits, returning whether any was taken. Peeks / advances as in __match_parallel.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);

extern "C" {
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

uint32_t func_800EABFC(uint32_t ret, uint32_t begp, uint32_t endp, uint32_t s, int32_t plus, int32_t minus) {
    volatile uint32_t b[2], e[2];
    b[0] = W(begp);
    b[1] = W(begp + 4);
    e[0] = W(endp);
    e[1] = W(endp + 4);
    uint32_t bi = (uint32_t)b, ei = (uint32_t)e;
    if (!at_end(bi, ei)) {
        fill(bi);
        int32_t c = (int8_t)B(bi + 4);
        if (c == plus) {
            bump(bi);
        } else if (c == minus) {
            push_back(s, '-');
            bump(bi);
        }
    }
    W(ret) = b[0];
    W(ret + 4) = b[1];
    return ret;
}

int func_800EAEE0(uint32_t beg, uint32_t end, uint32_t s, uint32_t unused, int32_t sep, uint32_t grouping, uint32_t okp) {
    int got = 0;
    int8_t group = 0;
    volatile uint8_t groups[0x40];
    volatile uint8_t *gp = groups;
    while (!at_end(beg, end)) {
        fill(beg);
        uint8_t ch = B(beg + 4);
        int32_t c = (int8_t)ch;
        int isok;
        if (c == sep) {
            ch = ',';
            isok = 1;
        } else {
            isok = (uint32_t)(c - '0') <= 9;
        }
        if (!isok)
            break;
        if (ch == ',') {
            *gp++ = (uint8_t)group;
            group = 0;
        } else {
            got = 1;
            push_back(s, ch);
            group = (int8_t)(group + 1);
        }
        bump(beg);
    }
    if (gp != groups)
        *gp++ = (uint8_t)group;
    W(okp) = (uint32_t)func_800DC5E8((uint32_t)groups, (uint32_t)gp, W(grouping), W(grouping + 4));
    return got;
}

int func_800EB1F8(uint32_t beg, uint32_t end, uint32_t s) {
    int got = 0;
    while (!at_end(beg, end)) {
        fill(beg);
        uint8_t ch = B(beg + 4);
        if ((uint8_t)(ch - '0') > 9)
            break;
        push_back(s, ch);
        got = 1;
        bump(beg);
    }
    return got;
}
}
