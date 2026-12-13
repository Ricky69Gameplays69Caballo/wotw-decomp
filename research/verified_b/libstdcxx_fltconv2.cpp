// GNU libstdc++ (GCC 2.95) float-conversion helper 0x800DE07C: scale a 64-bit mantissa by 10^exp10 using the tables of
// 64-bit powers (0x800FABF0) and their binary exponents (s16 at 0x800FAE70) -- positive exponents in steps of up to
// 11 x 10^28 starting at entry 26, negative ones up to 13 x 10^-28 starting at entry 37, then the remaining 10^1..10^27
// -- multiplying with 0x800DDE20, renormalising with 0x800DDF44 and accumulating the binary exponent in *bexp.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define POW64 0x800FABF0u
#define POW16 0x800FAE70u

extern "C" {
void func_800DDE20(uint32_t xh, uint32_t xl, uint32_t yh, uint32_t yl, uint32_t hi, uint32_t lo);
void func_800DDF44(uint32_t dst, uint32_t shifted, uint32_t mh, uint32_t ml, uint32_t rh, uint32_t rl);

static inline void step(uint32_t m, uint32_t idx, uint32_t bexp) {
    volatile uint32_t hi[2], lo[2], shifted[1];
    func_800DDE20(W(m), W(m + 4), W(POW64 + idx * 8), W(POW64 + idx * 8 + 4), (uint32_t)hi, (uint32_t)lo);
    func_800DDF44(m, (uint32_t)shifted, hi[0], hi[1], lo[0], lo[1]);
    W(bexp) = W(bexp) + (SH(POW16 + idx * 2) - shifted[0]);
}

void func_800DE07C(uint32_t m, int32_t e, uint32_t bexp) {
    W(bexp) = 0;
    int32_t rest, cnt = 0, maxstep, base;
    if (e > 0) {
        rest = e;
        if (rest > 27) {
            rest++;
            while (rest > 27) {
                rest -= 28;
                cnt++;
            }
        }
        maxstep = 11;
        base = 26;
    } else if (e < 0) {
        rest = e;
        do {
            cnt++;
            rest += 28;
        } while (rest < 0);
        maxstep = 13;
        base = 37;
    } else {
        return;
    }
    while (cnt != 0) {
        int32_t k = cnt > maxstep ? maxstep : cnt;
        cnt -= k;
        step(m, (uint32_t)(k - 1 + base), bexp);
    }
    if (rest != 0)
        step(m, (uint32_t)(rest - 1), bexp);
}
}
