// MSL double math (fdlibm): floor = func_80085E38, fmod = func_80085FAC, log = func_80086308.
#include <stdint.h>
extern "C" {

static inline int32_t __HI(double d) { union { double d; uint32_t w[2]; } u; u.d = d; return (int32_t)u.w[0]; }   // big-endian: high word first
static inline uint32_t __LO(double d) { union { double d; uint32_t w[2]; } u; u.d = d; return u.w[1]; }
static inline double mk(uint32_t hi, uint32_t lo) { union { double d; uint32_t w[2]; } u; u.w[0] = hi; u.w[1] = lo; return u.d; }

static const double huge = 1.0e300;

double func_80085E38(double x) {                              // floor
    int32_t i0 = __HI(x), i, j0;
    uint32_t i1 = __LO(x), j;
    j0 = ((i0 >> 20) & 0x7ff) - 0x3ff;
    if (j0 < 20) {
        if (j0 < 0) {                                         /* raise inexact if x != 0 */
            if (huge + x > 0.0) {                             /* return 0*sign(x) if |x|<1 */
                if (i0 >= 0) { i0 = i1 = 0; }
                else if (((i0 & 0x7fffffff) | i1) != 0) { i0 = (int32_t)0xbff00000; i1 = 0; }
            }
        } else {
            i = (0x000fffff) >> j0;
            if (((i0 & i) | i1) == 0) return x;               /* x is integral */
            if (huge + x > 0.0) {                             /* raise inexact flag */
                if (i0 < 0) i0 += (0x00100000) >> j0;
                i0 &= (~i); i1 = 0;
            }
        }
    } else if (j0 > 51) {
        if (j0 == 0x400) return x + x;                        /* inf or NaN */
        else return x;                                        /* x is integral */
    } else {
        i = ((uint32_t)(0xffffffff)) >> (j0 - 20);
        if ((i1 & i) == 0) return x;                          /* x is integral */
        if (huge + x > 0.0) {                                 /* raise inexact flag */
            if (i0 < 0) {
                if (j0 == 20) i0 += 1;
                else {
                    j = i1 + (1 << (52 - j0));
                    if (j < i1) i0 += 1;                      /* got a carry */
                    i1 = j;
                }
            }
            i1 &= (~i);
        }
    }
    return mk((uint32_t)i0, i1);
}

static const double Zero[] = {0.0, -0.0};

double func_80085FAC(double x, double y) {                    // fmod
    int32_t n, hx, hy, hz, ix, iy, sx, i;
    uint32_t lx, ly, lz;
    hx = __HI(x); lx = __LO(x);
    hy = __HI(y); ly = __LO(y);
    sx = hx & 0x80000000;                                     /* sign of x */
    hx ^= sx;                                                 /* |x| */
    hy &= 0x7fffffff;                                         /* |y| */
    if ((hy | ly) == 0 || (hx >= 0x7ff00000) ||               /* y=0,or x not finite */
        ((hy | ((ly | -ly) >> 31)) > 0x7ff00000))             /* or y is NaN */
        return (x * y) / (x * y);
    if (hx <= hy) {
        if ((hx < hy) || (lx < ly)) return x;                 /* |x|<|y| return x */
        if (lx == ly) return Zero[(uint32_t)sx >> 31];        /* |x|=|y| return x*0*/
    }
    if (hx < 0x00100000) {                                    /* subnormal x */
        if (hx == 0) { for (ix = -1043, i = lx; i > 0; i <<= 1) ix -= 1; }
        else { for (ix = -1022, i = (hx << 11); i > 0; i <<= 1) ix -= 1; }
    } else ix = (hx >> 20) - 1023;
    if (hy < 0x00100000) {                                    /* subnormal y */
        if (hy == 0) { for (iy = -1043, i = ly; i > 0; i <<= 1) iy -= 1; }
        else { for (iy = -1022, i = (hy << 11); i > 0; i <<= 1) iy -= 1; }
    } else iy = (hy >> 20) - 1023;
    if (ix >= -1022) hx = 0x00100000 | (0x000fffff & hx);
    else {
        n = -1022 - ix;
        if (n <= 31) { hx = (hx << n) | (lx >> (32 - n)); lx <<= n; }
        else { hx = lx << (n - 32); lx = 0; }
    }
    if (iy >= -1022) hy = 0x00100000 | (0x000fffff & hy);
    else {
        n = -1022 - iy;
        if (n <= 31) { hy = (hy << n) | (ly >> (32 - n)); ly <<= n; }
        else { hy = ly << (n - 32); ly = 0; }
    }
    n = ix - iy;
    while (n--) {
        hz = hx - hy; lz = lx - ly; if (lx < ly) hz -= 1;
        if (hz < 0) { hx = hx + hx + (lx >> 31); lx = lx + lx; }
        else {
            if ((hz | lz) == 0) return Zero[(uint32_t)sx >> 31];
            hx = hz + hz + (lz >> 31); lx = lz + lz;
        }
    }
    hz = hx - hy; lz = lx - ly; if (lx < ly) hz -= 1;
    if (hz >= 0) { hx = hz; lx = lz; }
    if ((hx | lx) == 0) return Zero[(uint32_t)sx >> 31];
    while (hx < 0x00100000) { hx = hx + hx + (lx >> 31); lx = lx + lx; iy -= 1; }
    if (iy >= -1022) {                                        /* normalize output */
        hx = ((hx - 0x00100000) | ((iy + 1023) << 20));
        x = mk((uint32_t)(hx | sx), lx);
    } else {                                                  /* subnormal output */
        n = -1022 - iy;
        if (n <= 20) { lx = (lx >> n) | ((uint32_t)hx << (32 - n)); hx >>= n; }
        else if (n <= 31) { lx = (hx << (32 - n)) | (lx >> n); hx = sx; }
        else { lx = hx >> (n - 32); hx = sx; }
        x = mk((uint32_t)(hx | sx), lx);
        x *= 1.0;                                             /* create necessary signal */
    }
    return x;                                                 /* exact output */
}

static const double two54 = 1.80143985094819840000e+16, ln2_hi = 6.93147180369123816490e-01, ln2_lo = 1.90821492927058770002e-10,
                    Lg1 = 6.666666666666735130e-01, Lg2 = 3.999999999940941908e-01, Lg3 = 2.857142874366239149e-01,
                    Lg4 = 2.222219843214978396e-01, Lg5 = 1.818357216161805012e-01, Lg6 = 1.531383769920937332e-01,
                    Lg7 = 1.479819860511658591e-01;

double func_80086308(double x) {                              // log
    double hfsq, f, s, z, R, w, t1, t2, dk, lo;
    int32_t k, hx, i, j;
    uint32_t lx;
    hx = __HI(x); lx = __LO(x);
    k = 0;
    if (hx < 0x00100000) {                                    /* x < 2**-1022  */
        if (((hx & 0x7fffffff) | lx) == 0) return -two54 / 0.0;   /* log(+-0)=-inf */
        if (hx < 0) return (x - x) / 0.0;                     /* log(-#) = NaN */
        k -= 54; x *= two54;                                  /* subnormal number, scale up x */
        hx = __HI(x);
    }
    if (hx >= 0x7ff00000) return x + x;
    k += (hx >> 20) - 1023;
    hx &= 0x000fffff;
    i = (hx + 0x95f64) & 0x100000;
    x = mk((uint32_t)(hx | (i ^ 0x3ff00000)), __LO(x));       /* normalize x or x/2 */
    k += (i >> 20);
    f = x - 1.0;
    if ((0x000fffff & (2 + hx)) < 3) {                        /* |f| < 2**-20 */
        if (f == 0.0) {
            if (k == 0) return 0.0;
            dk = (double)k;
            lo = dk * ln2_lo;
            return dk * ln2_hi + lo;
        }
        R = f * f * (0.5 - 0.33333333333333333 * f);
        if (k == 0) return f - R;
        dk = (double)k;
        lo = dk * ln2_lo;
        return dk * ln2_hi - ((R - lo) - f);
    }
    s = f / (2.0 + f);
    dk = (double)k;
    z = s * s;
    i = hx - 0x6147a;
    w = z * z;
    j = 0x6b851 - hx;
    t1 = Lg2 + w * (Lg4 + w * Lg6);
    t2 = Lg1 + w * (Lg3 + w * (Lg5 + w * Lg7));
    t2 = z * t2;
    i |= j;
    R = w * t1 + t2;
    if (i > 0) {
        hfsq = 0.5 * f;
        hfsq = hfsq * f;
        if (k == 0) {
            double u = hfsq + R;
            double su = s * u;                                /* not fused in the original */
            return f - (hfsq - su);
        }
        lo = dk * ln2_lo;
        double u = hfsq + R;
        return dk * ln2_hi - ((hfsq - (s * u + lo)) - f);
    }
    if (k == 0) {
        double u = f - R;
        double su = s * u;
        return f - su;
    }
    lo = dk * ln2_lo;
    double u = f - R;
    return dk * ln2_hi - ((s * u - lo) - f);
}
}

