// MSL double math (fdlibm e_log10.c): log10 = func_80086604, built on __ieee754_log (func_80086308).
#include <stdint.h>
extern "C" {

static inline int32_t __HI(double d) { union { double d; uint32_t w[2]; } u; u.d = d; return (int32_t)u.w[0]; }   // big-endian: high word first
static inline uint32_t __LO(double d) { union { double d; uint32_t w[2]; } u; u.d = d; return u.w[1]; }
static inline double mk(uint32_t hi, uint32_t lo) { union { double d; uint32_t w[2]; } u; u.w[0] = hi; u.w[1] = lo; return u.d; }

double func_80086308(double x);                               // __ieee754_log

static const double two54 = 1.80143985094819840000e+16,      /* 0x43500000, 0x00000000 */
    ivln10 = 4.34294481903251816668e-01,                      /* 0x3FDBCB7B, 0x1526E50E */
    log10_2hi = 3.01029995663611771306e-01,                   /* 0x3FD34413, 0x509F6000 */
    log10_2lo = 3.69423907715893078616e-13;                   /* 0x3D59FEF3, 0x11F12B36 */
static const double zero = 0.0;

double func_80086604(double x) {                              // log10
    double y, z;
    int32_t i, k, hx;
    uint32_t lx;

    hx = __HI(x);
    lx = __LO(x);
    k = 0;
    if (hx < 0x00100000) {                                    /* x < 2**-1022  */
        if (((hx & 0x7fffffff) | lx) == 0)
            return -two54 / zero;                             /* log(+-0)=-inf */
        if (hx < 0) return (x - x) / zero;                    /* log(-#) = NaN */
        k -= 54;
        x *= two54;                                           /* subnormal number, scale up x */
        hx = __HI(x);
    }
    if (hx >= 0x7ff00000) return x + x;
    k += (hx >> 20) - 1023;
    i = ((uint32_t)k & 0x80000000) >> 31;
    hx = (hx & 0x000fffff) | ((0x3ff - i) << 20);
    y = (double)(k + i);
    x = mk(hx, __LO(x));
    z = y * log10_2lo + ivln10 * func_80086308(x);
    return z + y * log10_2hi;
}
}
