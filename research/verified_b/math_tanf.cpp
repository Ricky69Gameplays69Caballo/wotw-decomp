// fdlibm s_tanf.c: tanf (0x800ACA90) on __kernel_tanf (0x800ACB10) and __ieee754_rem_pio2f (0x80081760).
#include <stdint.h>
extern "C" {

float func_800ACB10(float x, float y, int iy);                  // __kernel_tanf
int func_80081760(float x, float *y);                           // __ieee754_rem_pio2f

float func_800ACA90(float x) {
    float y[2], z = 0.0f;
    int32_t n, ix;
    union { float f; int32_t i; } u;
    u.f = x;
    ix = u.i & 0x7fffffff;
    if (ix <= 0x3f490fda)                                       /* |x| ~< pi/4 */
        return func_800ACB10(x, z, 1);
    else if (ix >= 0x7f800000)                                  /* tan(Inf or NaN) is NaN */
        return x - x;
    n = func_80081760(x, y);                                    /* argument reduction needed */
    return func_800ACB10(y[0], y[1], 1 - ((n & 1) << 1));       /*   1 -- n even, -1 -- n odd */
}
}
