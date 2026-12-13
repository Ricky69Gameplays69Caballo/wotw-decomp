// MSL k_cosf.c / k_sinf.c (fdlibm single precision kernels): func_800815C8 = __kernel_cosf(x, y), func_800816B4 = __kernel_sinf(x, y, iy).
#include <stdint.h>
extern "C" {

static const float one = 1.0f, half = 0.5f;
static const float S1 = -1.6666667163e-01f, S2 = 8.3333337680e-03f, S3 = -1.9841270114e-04f, S4 = 2.7557314297e-06f,
                   S5 = -2.5050759689e-08f, S6 = 1.5896910177e-10f;
static const float C1 = 4.1666667908e-02f, C2 = -1.3888889225e-03f, C3 = 2.4801587642e-05f, C4 = -2.7557314297e-07f,
                   C5 = 2.0875723372e-09f, C6 = -1.1359647598e-11f;

static inline uint32_t bits(float f) { union { float f; uint32_t u; } v; v.f = f; return v.u; }
static inline float from(uint32_t u) { union { float f; uint32_t u; } v; v.u = u; return v.f; }

float func_800815C8(float x, float y) {
    float a, hz, z, r, qx;
    int32_t ix = (int32_t)(bits(x) & 0x7fffffff);
    if (ix < 0x32000000) {                                   /* |x| < 2**-27 */
        if ((int)x == 0) return one;                         /* generate inexact */
    }
    z = x * x;
    r = z * (C1 + z * (C2 + z * (C3 + z * (C4 + z * (C5 + z * C6)))));
    if (ix < 0x3e99999a) return one - ((float)0.5 * z - (z * r - x * y));    /* if |x| < 0.3 */
    if (ix > 0x3f480000) qx = (float)0.28125;                /* x > 0.78125 */
    else qx = from((uint32_t)(ix - 0x01000000));             /* x/4 */
    hz = (float)0.5 * z - qx;
    a = one - qx;
    return a - (hz - (z * r - x * y));
}

float func_800816B4(float x, float y, int iy) {
    float z, r, v;
    int32_t ix = (int32_t)(bits(x) & 0x7fffffff);
    if (ix < 0x32000000) {                                   /* |x| < 2**-27 */
        if ((int)x == 0) return x;                           /* generate inexact */
    }
    z = x * x;
    v = z * x;
    r = S2 + z * (S3 + z * (S4 + z * (S5 + z * S6)));
    if (iy == 0) return x + v * (S1 + z * r);
    float vs = v * S1;                                       /* MWCC does not fuse this product into the subtraction */
    return x - ((z * (half * y - v * r) - y) - vs);
}
}

