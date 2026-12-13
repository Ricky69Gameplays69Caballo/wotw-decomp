// libstdc++ (GCC 2.95) num_get float text collection (0x800EB484): with the numpunct at ios +0x40 (decimal_point /
// thousands_sep through vtable +0xC slots +0x10 / +0x18) take an optional sign (0x800EABFC on copies, then adopt the
// advanced begin), the integer digits (grouped through 0x800EAEE0 when ios +0x44 holds a grouping, else 0x800EB1F8),
// a decimal point appended as '.' plus fraction digits, and -- when any digit was seen -- an 'e' / 'E' exponent
// appended as 'e' with its own sign and digits. Returns whether the text is usable (digits seen, or exponent digits).
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);

extern "C" {
void func_800ADEB0(uint32_t self, uint32_t n);
void func_800EABFC(uint32_t ret, uint32_t begp, uint32_t endp, uint32_t s, int32_t plus, int32_t minus);
int func_800EAEE0(uint32_t beg, uint32_t end, uint32_t s, uint32_t unused, int32_t sep, uint32_t grouping, uint32_t okp);
int func_800EB1F8(uint32_t beg, uint32_t end, uint32_t s, uint32_t unused);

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

static inline void take_sign(uint32_t beg, uint32_t end, uint32_t s) {
    volatile uint32_t b[2], e[2], r[2];
    b[0] = W(beg);
    b[1] = W(beg + 4);
    e[0] = W(end);
    e[1] = W(end + 4);
    func_800EABFC((uint32_t)r, (uint32_t)b, (uint32_t)e, s, '+', '-');
    W(beg) = r[0];
    W(beg + 4) = r[1];
}

int func_800EB484(uint32_t s, uint32_t beg, uint32_t end, uint32_t ios) {
    uint32_t np = W(ios + 0x40);
    volatile uint32_t okflag = 1;
    volatile uint8_t scratch[0x10];
    uint32_t vt = W(np + 0xC);
    int32_t dp = (int8_t)((VFn0)W(vt + 0x14))(np + SH(vt + 0x10));
    vt = W(np + 0xC);
    int32_t sep = (int8_t)((VFn0)W(vt + 0x1C))(np + SH(vt + 0x18));
    take_sign(beg, end, s);
    int got;
    if (W(ios + 0x48) != W(ios + 0x44))
        got = func_800EAEE0(beg, end, s, (uint32_t)scratch, sep, ios + 0x44, (uint32_t)&okflag);
    else
        got = func_800EB1F8(beg, end, s, (uint32_t)scratch);
    int frac = 0;
    if (!at_end(beg, end)) {
        fill(beg);
        if ((int8_t)B(beg + 4) == dp) {
            push_back(s, '.');
            bump(beg);
            frac = func_800EB1F8(beg, end, s, (uint32_t)scratch);
        }
    }
    int res = got != 0 || frac != 0;
    if (res && !at_end(beg, end)) {
        fill(beg);
        int ex = B(beg + 4) == 'e';
        if (!ex) {
            fill(beg);
            ex = B(beg + 4) == 'E';
        }
        if (ex) {
            push_back(s, 'e');
            bump(beg);
            take_sign(beg, end, s);
            res = func_800EB1F8(beg, end, s, (uint32_t)scratch);
        }
    }
    return res;
}
}
