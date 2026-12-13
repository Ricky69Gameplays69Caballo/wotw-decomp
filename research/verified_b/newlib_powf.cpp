// newlib math/ef_pow.c: __ieee754_powf (0x800D1554). The fdlibm single-precision pow: special cases for y = 0 / NaN /
// +-inf / +-1 / 2 / 0.5 and x = +-0 / +-inf / +-1, the |1-x| tiny path for huge |y|, log2(x) in extra precision with
// split hi/lo parts, then 2**(y*log2 x) with over/underflow checks and scalbnf (0x800823FC) for subnormal results.
// Constants are read from their SDA slots (0x802598A8..0x80259930) and the bp / dp_h / dp_l tables (0x8025AE08 / 10 /
// 18); huge*huge and tiny*tiny were folded by GCC into the constants at 0x802598B0 / 0x802598AC. The multiply-adds
// GCC fused are written as explicit fmadds / fmsubs.
#include <stdint.h>

extern "C" {
float func_800814C8(float x);          // fabsf
float func_800810E4(float x);           // sqrtf
float func_800823FC(float x, int n);   // scalbnf

#define F(a) (*(const volatile float *)(uint32_t)(a))
#define ONE F(0x802598A8)
#define ZERO F(0x802598AC)
#define HUGE2 F(0x802598B0)
#define BP(k) F(0x8025AE08 + (k) * 4)
#define DP_H(k) F(0x8025AE10 + (k) * 4)
#define DP_L(k) F(0x8025AE18 + (k) * 4)

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}
static inline float fmsubs(float a, float b, float c) {
    float r;
    __asm__("fmsubs %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}
static inline int32_t bits(float f) {
    union {
        float f;
        int32_t i;
    } u;
    u.f = f;
    return u.i;
}
static inline float fbits(int32_t i) {
    union {
        float f;
        int32_t i;
    } u;
    u.i = i;
    return u.f;
}
static inline float trunc12(float f) {
    return fbits(bits(f) & 0xFFFFF000);
}

float func_800D1554(float x, float y) {
    int32_t hx = bits(x), hy = bits(y);
    int32_t ix = hx & 0x7FFFFFFF, iy = hy & 0x7FFFFFFF;
    float t1, t2, s, one;

    if (iy == 0)
        return ONE;
    if (ix > 0x7F800000 || iy > 0x7F800000)
        return x + y;

    int32_t yisint = 0;
    if (hx < 0) {
        if (iy > 0x4B7FFFFF) {
            yisint = 2;
        } else if (iy > 0x3F7FFFFF) {
            int32_t sh = 0x96 - (iy >> 23);
            int32_t j = iy >> sh;
            if ((j << sh) == iy)
                yisint = 2 - (j & 1);
        }
    }

    if (iy == 0x7F800000) {
        if (ix == 0x3F800000)
            return y - y;
        if (ix > 0x3F800000)
            return hy >= 0 ? y : ZERO;
        return hy < 0 ? -y : ZERO;
    }
    if (iy == 0x3F800000)
        return hy < 0 ? ONE / x : x;
    if (hy == 0x40000000)
        return x * x;
    if (hy == 0x3F000000 && hx >= 0)
        return func_800810E4(x);

    float ax = func_800814C8(x);
    if (ix == 0x7F800000 || ix == 0 || ix == 0x3F800000) {
        float z = ax;
        if (hy < 0)
            z = ONE / z;
        if (hx < 0) {
            if (((ix - 0x3F800000) | yisint) == 0) {
                float d = z - z;
                z = d / d;
            } else if (yisint == 1) {
                z = -z;
            }
        }
        return z;
    }

    int32_t nsign = (uint32_t)hx >> 31;
    if (((nsign - 1) | yisint) == 0) {
        float d = x - x;
        return d / d;
    }

    if (iy > 0x4D000000) {
        if (ix <= 0x3F7FFFF7)
            return hy < 0 ? HUGE2 : ZERO;
        if (ix > 0x3F800007)
            return hy <= 0 ? ZERO : HUGE2;
        one = ONE;
        float t = ax - one;
        float w = t * t * (F(0x802598BC) - t * (F(0x802598B8) - t * F(0x802598B4)));
        float u = t * F(0x802598C0);
        float v = fmsubs(t, F(0x802598C4), w * F(0x802598C8));
        t1 = trunc12(u + v);
        t2 = v - (t1 - u);
    } else {
        int32_t n = 0;
        if (ix <= 0x007FFFFF) {
            ax = ax * F(0x802598CC);
            n = -24;
            ix = bits(ax);
        }
        n += (ix >> 23) - 127;
        int32_t j = ix & 0x007FFFFF;
        int32_t k;
        ix = j | 0x3F800000;
        if (j <= 0x1CC471) {
            k = 0;
        } else if (j <= 0x5DB3D6) {
            k = 1;
        } else {
            k = 0;
            n += 1;
            ix -= 0x00800000;
        }
        ax = fbits(ix);
        float bp = BP(k);
        one = ONE;
        float v = one / (ax + bp);
        float u = ax - bp;
        float ss = u * v;
        float s_h = trunc12(ss);
        float t_h = fbits(((ix >> 1) | 0x20000000) + 0x00040000 + (k << 21));
        float t_l = ax - (t_h - bp);
        float s2 = ss * ss;
        float poly = fmadds(s2, F(0x802598D0), F(0x802598D4));
        poly = fmadds(s2, poly, F(0x802598D8));
        poly = fmadds(s2, poly, F(0x802598B8));
        poly = fmadds(s2, poly, F(0x802598DC));
        poly = fmadds(s2, poly, F(0x802598E0));
        float s_l = v * ((u - s_h * t_h) - s_h * t_l);
        float r = fmadds(s2 * s2, poly, s_l * (s_h + ss));
        s2 = s_h * s_h;
        t_h = trunc12((s2 + F(0x802598E4)) + r);
        t_l = r - ((t_h - F(0x802598E4)) - s2);
        v = fmadds(s_l, t_h, t_l * ss);
        u = s_h * t_h;
        float p_h = trunc12(u + v);
        float p_l = v - (p_h - u);
        float z_l = fmadds(p_h, F(0x802598EC), p_l * F(0x802598F0)) + DP_L(k);
        float z_h = p_h * F(0x802598E8);
        float t = (float)n;
        float dh = DP_H(k);
        t1 = trunc12(((z_h + z_l) + dh) + t);
        t2 = z_l - (((t1 - t) - dh) - z_h);
    }

    s = one;
    if (((nsign - 1) | (yisint - 1)) == 0)
        s = F(0x80259900);

    float y1 = trunc12(y);
    float p_l = fmadds(y - y1, t1, y * t2);
    float p_h = y1 * t1;
    float z = p_l + p_h;
    int32_t j = bits(z);
    float c;
    if (j > 0x43000000) {
        c = F(0x80259904);
        return s * c * c;
    } else if (j == 0x43000000) {
        if (p_l + F(0x80259908) > z - p_h) {
            c = F(0x80259904);
            return s * c * c;
        }
    } else if ((j & 0x7FFFFFFF) > 0x43160000) {
        c = F(0x8025990C);
        return s * c * c;
    } else if (j == (int32_t)0xC3160000) {
        if (p_l <= z - p_h) {
            c = F(0x8025990C);
            return s * c * c;
        }
    }

    int32_t i = j & 0x7FFFFFFF;
    int32_t n = 0;
    if (i > 0x3F000000) {
        int32_t k = (i >> 23) - 0x7F;
        n = j + (0x00800000 >> (k + 1));
        k = ((n >> 23) & 0xFF) - 0x7F;
        float t = fbits(n & ~(0x007FFFFF >> k));
        n = ((n & 0x007FFFFF) | 0x00800000) >> (23 - k);
        if (j < 0)
            n = -n;
        p_h -= t;
    }
    float t = trunc12(p_l + p_h);
    float u = t * F(0x80259910);
    float v = fmadds(p_l - (t - p_h), F(0x80259914), t * F(0x80259918));
    z = u + v;
    float w = v - (z - u);
    t = z * z;
    float poly = fmadds(t, F(0x8025991C), F(0x80259920));
    poly = fmadds(t, poly, F(0x80259924));
    poly = fmadds(t, poly, F(0x80259928));
    poly = fmadds(t, poly, F(0x8025992C));
    t1 = z - t * poly;
    float r = (z * t1) / (t1 - F(0x80259930)) - fmadds(z, w, w);
    z = one - (r - z);
    j = bits(z) + (n << 23);
    if ((j >> 23) <= 0)
        z = func_800823FC(z, n);
    else
        z = fbits(j);
    return s * z;
}
}
