// newlib libm bit-test helpers (0x800E1AE4..0x800E1BD4): __isnand, __isinfd, __finite and copysign, all working on the
// IEEE double image of f1.
#include <stdint.h>

extern "C" {
static inline uint64_t bits(double v) {
    union {
        double d;
        uint64_t u;
    } x;
    x.d = v;
    return x.u;
}

int func_800E1AE4(double v) {   // __isnand
    uint64_t u = bits(v);
    uint32_t hx = (uint32_t)(u >> 32) & 0x7FFFFFFFu, lx = (uint32_t)u;
    hx |= (lx | (0u - lx)) >> 31;
    return (int)((0x7FF00000u - hx) >> 31);
}

int func_800E1B1C(double v) {   // __isinfd
    uint64_t u = bits(v);
    uint32_t hx = (uint32_t)(u >> 32) & 0x7FFFFFFFu, lx = (uint32_t)u;
    hx |= (lx | (0u - lx)) >> 31;
    uint32_t t = 0x7FF00000u - hx;
    return (int)(1 - ((t | (0u - t)) >> 31));
}

int func_800E1B60(double v) {   // __finite
    uint32_t hx = (uint32_t)(bits(v) >> 32) & 0x7FFFFFFFu;
    return (int)((hx - 0x7FF00000u) >> 31);
}

double func_800E1B84(double x, double y) {   // copysign
    uint64_t ux = bits(x), uy = bits(y);
    uint64_t r = (ux & 0x7FFFFFFFFFFFFFFFull) | (uy & 0x8000000000000000ull);
    union {
        uint64_t u;
        double d;
    } o;
    o.u = r;
    return o.d;
}
}
