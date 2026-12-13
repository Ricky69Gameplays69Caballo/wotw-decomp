// MSL e_atan2f.c (fdlibm single precision; MSL uses pi rounded toward zero, so pi_lo is positive and no tiny term): func_80080EC4 = atan2f(y, x).
#include <stdint.h>
extern "C" {
float func_800811DC(float x);                                      // atanf

static const float tiny = 0.0f, zero = 0.0f, pi_o_4 = 7.853981853e-01f, pi_o_2 = 1.570796371e+00f, pi = 3.141592503e+00f,
                   pi_lo = 1.509957883e-07f;

static inline uint32_t bits(float f) { union { float f; uint32_t u; } v; v.f = f; return v.u; }
static inline float from(uint32_t u) { union { float f; uint32_t u; } v; v.u = u; return v.f; }

float func_80080EC4(float y, float x) {
    float z;
    int32_t k, m, hx, hy, ix, iy;
    hx = (int32_t)bits(x); ix = hx & 0x7fffffff;
    hy = (int32_t)bits(y); iy = hy & 0x7fffffff;
    if (ix > 0x7f800000 || iy > 0x7f800000) return x + y;           /* x or y is NaN */
    if (hx == 0x3f800000) return func_800811DC(y);                  /* x=1.0 */
    m = ((hy >> 31) & 1) | ((hx >> 30) & 2);                        /* 2*sign(x)+sign(y) */
    if (iy == 0) {                                                  /* when y = 0 */
        switch (m) {
        case 0:
        case 1: return y;
        case 2: return pi + tiny;
        case 3: return -pi - tiny;
        }
    }
    if (ix == 0) return (hy < 0) ? -pi_o_2 - tiny : pi_o_2 + tiny; /* when x = 0 */
    if (ix == 0x7f800000) {                                         /* when x is INF */
        if (iy == 0x7f800000) {
            switch (m) {
            case 0: return pi_o_4 + tiny;
            case 1: return -pi_o_4 - tiny;
            case 2: return 2.356194496e+00f;
            case 3: return -2.356194496e+00f;
            }
        } else {
            switch (m) {
            case 0: return zero;
            case 1: return -zero;
            case 2: return pi + tiny;
            case 3: return -pi - tiny;
            }
        }
    }
    if (iy == 0x7f800000) return (hy < 0) ? -pi_o_2 - tiny : pi_o_2 + tiny;   /* when y is INF */
    k = (iy - ix) >> 23;                                            /* compute y/x */
    if (k > 60) z = 1.57079649e+00f;                    /* |y/x| > 2**60 */
    else if (hx < 0 && k < -60) z = 0.0f;                           /* |y|/x < -2**60 */
    else {
        float q = y / x;
        z = func_800811DC(from(bits(q) & 0x7fffffff));              /* atan(|y/x|) */
    }
    switch (m) {
    case 0: return z;                                               /* atan(+,+) */
    case 1: return from(bits(z) ^ 0x80000000u);                     /* atan(-,+) */
    case 2: return pi - (z - pi_lo);                                /* atan(+,-) */
    default: return (z - pi_lo) - pi;                               /* atan(-,-) */
    }
}
}

