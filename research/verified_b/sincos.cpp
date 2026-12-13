// MSL e_sinf/cosf wrappers: cosf = 0x800813EC, sinf = 0x800814EC. Argument reduction by __ieee754_rem_pio2f (func_80081760), kernels func_800815C8 / func_800816B4.
#include <stdint.h>
extern "C" {
float func_800815C8(float x, float y);                    // __kernel_cosf
float func_800816B4(float x, float y, int iy);            // __kernel_sinf
int func_80081760(float x, float *y);                     // __ieee754_rem_pio2f

static inline uint32_t bits(float f) { union { float f; uint32_t u; } v; v.f = f; return v.u; }

float func_800813EC(float x) {                            // cosf
    float y[2];
    int32_t ix = (int32_t)(bits(x) & 0x7fffffff);
    if (ix <= 0x3f490fd8) return func_800815C8(x, 0.0f);
    if (ix >= 0x7f800000) return x - x;                   /* cos(Inf or NaN) is NaN */
    int n = func_80081760(x, y);
    switch (n & 3) {
    case 0:  return func_800815C8(y[0], y[1]);
    case 1:  return -func_800816B4(y[0], y[1], 1);
    case 2:  return -func_800815C8(y[0], y[1]);
    default: return func_800816B4(y[0], y[1], 1);
    }
}

float func_800814EC(float x) {                            // sinf
    float y[2];
    int32_t ix = (int32_t)(bits(x) & 0x7fffffff);
    if (ix <= 0x3f490fd8) return func_800816B4(x, 0.0f, 0);
    if (ix >= 0x7f800000) return x - x;                   /* sin(Inf or NaN) is NaN */
    int n = func_80081760(x, y);
    switch (n & 3) {
    case 0:  return func_800816B4(y[0], y[1], 1);
    case 1:  return func_800815C8(y[0], y[1]);
    case 2:  return -func_800816B4(y[0], y[1], 1);
    default: return -func_800815C8(y[0], y[1]);
    }
}
}
