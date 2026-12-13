// CodeWarrior PPC runtime 64-bit divide / remainder (behavioural reconstruction; the original uses a Knuth-D kernel, this is a shift-subtract equivalent).
//   func_80086C70 = __div2i, func_80087234 = __mod2i, func_80087788 = __div2u, func_80087C6C = __mod2u
// Division by zero: the original executes a divide-by-zero (divwu with 0) and yields whatever the hardware leaves; callers never pass zero.
#include <stdint.h>
extern "C" {

static uint64_t udivmod(uint64_t a, uint64_t b, uint64_t *rem) {
    uint64_t q = 0, r = 0;
    if (b == 0) { *rem = 0; return a; }                      // observed result of the original's divide-by-zero path: quotient = dividend, remainder = 0
    for (int i = 63; i >= 0; --i) {
        r = (r << 1) | ((a >> i) & 1u);
        if (r >= b) { r -= b; q |= (uint64_t)1 << i; }
    }
    *rem = r;
    return q;
}

uint64_t func_80087788(uint64_t a, uint64_t b) { uint64_t r; return udivmod(a, b, &r); }
uint64_t func_80087C6C(uint64_t a, uint64_t b) { uint64_t r; udivmod(a, b, &r); return r; }

int64_t func_80086C70(int64_t a, int64_t b) {
    uint64_t ua = a < 0 ? 0 - (uint64_t)a : (uint64_t)a, ub = b < 0 ? 0 - (uint64_t)b : (uint64_t)b, r;
    uint64_t q = udivmod(ua, ub, &r);
    return ((a < 0) != (b < 0)) ? -(int64_t)q : (int64_t)q;
}
int64_t func_80087234(int64_t a, int64_t b) {
    uint64_t ua = a < 0 ? 0 - (uint64_t)a : (uint64_t)a, ub = b < 0 ? 0 - (uint64_t)b : (uint64_t)b, r;
    udivmod(ua, ub, &r);
    return a < 0 ? -(int64_t)r : (int64_t)r;
}
}
