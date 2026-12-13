// MSL k_tanf.c (fdlibm single precision): func_800ACB10 = __kernel_tanf(x, y, iy).
#include <stdint.h>
extern "C" {

static const float one = 1.0f, pio4 = 7.8539812565e-01f, pio4lo = 3.7748947079e-08f;
static const float T[] = {3.3333334327e-01f, 1.3333334029e-01f, 5.3968254477e-02f, 2.1869488060e-02f, 8.8632395491e-03f, 3.5920790397e-03f,
                          1.4562094584e-03f, 5.8804126456e-04f, 2.4646313977e-04f, 7.8179444245e-05f, 7.1407252108e-05f, -1.8558637748e-05f,
                          2.5907305826e-05f};

static inline uint32_t bits(float f) { union { float f; uint32_t u; } v; v.f = f; return v.u; }
static inline float from(uint32_t u) { union { float f; uint32_t u; } v; v.u = u; return v.f; }

float func_800ACB10(float x, float y, int iy) {
    float z, r, v, w, s;
    int32_t ix, hx;
    hx = (int32_t)bits(x);
    ix = hx & 0x7fffffff;                                    /* high word of |x| */
    if (ix < 0x31800000) {                                   /* x < 2**-28 */
        if ((int)x == 0) {                                   /* generate inexact */
            if (((ix | (iy + 1)) == 0)) return one / from(bits(x) & 0x7fffffff);
            return (iy == 1) ? x : -one / x;
        }
    }
    if (ix >= 0x3f2ca140) {                                  /* |x|>=0.6744 */
        if (hx < 0) { x = -x; y = -y; }
        z = pio4 - x;
        w = pio4lo - y;
        x = z + w; y = 0.0f;
    }
    z = x * x;
    w = z * z;
    r = T[1] + w * (T[3] + w * (T[5] + w * (T[7] + w * (T[9] + w * T[11]))));
    v = T[2] + w * (T[4] + w * (T[6] + w * (T[8] + w * (T[10] + w * T[12]))));
    s = z * x;
    r = r + z * v;                                           /* the original fuses z * v into the sum r + v */
    r = y + z * (s * r + y);
    r += T[0] * s;
    w = x + r;
    if (ix >= 0x3f2ca140) {
        v = (float)iy;
        float q = x - (w * w / (w + v) - r);
        q = q + q;                                           /* 2.0 * q: the original adds (fadds) instead of multiplying */
        return (float)(1 - ((hx >> 30) & 2)) * (v - q);
    }
    if (iy == 1) return w;
    float a, t;                                              /* compute -1.0/(x+r) accurately */
    z = from(bits(w) & 0xfffff000);
    v = r - (z - x);                                         /* z+v = r+x */
    t = a = -(float)1.0 / w;                                 /* a = -1.0/w */
    t = from(bits(t) & 0xfffff000);
    s = (float)1.0 + t * z;
    return t + a * (s + t * v);
}
}
