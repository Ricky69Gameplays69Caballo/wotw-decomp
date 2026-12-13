// func_80081760 = __ieee754_rem_pio2f (0x80081760, 848 B) and func_80081AB0 = __kernel_rem_pio2f (0x80081AB0, ~0x884 B).
// Structure follows the fdlibm single-precision sources the CodeWarrior MSL math library was derived from; constants live in the small-data area
// (offsets from r13 given in comments) and in the read-only tables referenced from r13.
#include "H_common.h"

extern "C" {
static inline float fmadds(float a, float b, float c) { float r; asm("fmadds %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c)); return r; }
static inline float fmsubs(float a, float b, float c) { float r; asm("fmsubs %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c)); return r; }
static inline float fabsf(float v) { return v < 0 ? -v : v; }

static inline uint32_t fbits(float f) { union { float f; uint32_t u; } v; v.f = f; return v.u; }
static inline float    ffrom(uint32_t u) { union { float f; uint32_t u; } v; v.u = u; return v.f; }
static inline float sd(int32_t off) { return *reinterpret_cast<volatile float *>(0x802613A0u + off); }

typedef float (*ScalbnF)(float, int);
typedef float (*FloorF)(float);
static const ScalbnF scalbnf_ = reinterpret_cast<ScalbnF>(0x800823FCu);
static const FloorF  floorf_  = reinterpret_cast<FloorF>(0x80082334u);

// ---- func_80081AB0 : int __kernel_rem_pio2f(float *x, float *y, int e0, int nx, int prec, const int32_t *ipio2)
// registers on entry: r3 = x, r4 = y, r5 = e0, r6 = nx, r7 = prec, r8 = ipio2 ; returns n & 7
//   init_jk[] at r13-0x6FB0 ; PIo2[] (8 floats) at r13-0x6FA4 ; zero r13-0x7F30 ; two24 r13-0x7F2C ; twon24 r13-0x7F28 ;
//   0.125 (r13-0x7F20) and 8.0 (r13-0x7F24) scale factors ; 0.5 r13-0x7F1C ; one r13-0x7F18 ; 2^23+ constants r13-0x7F38 (int->float bias, 0x4330000080000000)
int func_80081AB0(float *x, float *y, int e0, int nx, int prec, const int32_t *ipio2) {
    const int32_t *init_jk = reinterpret_cast<const int32_t *>(0x802613A0u - 0x6FB0u);
    const float   *PIo2    = reinterpret_cast<const float   *>(0x802613A0u - 0x6FA4u);
    const float zero = sd(-0x7F30), one = sd(-0x7F18), two24 = sd(-0x7F28), twon24 = sd(-0x7F2C), half = sd(-0x7F1C);

    int iq[20]; float f[20], fq[20], q[20];
    const int jk = init_jk[prec];                               // r27
    const int jp = jk;                                          // jp = jk
    const int jx = nx - 1;                                      // r29
    int jv = (e0 - 3) / 8;                                      // r24 : (e0-3)/8 rounded toward zero via srawi
    if (jv < 0) jv = 0;
    int q0 = e0 - 8 * (jv + 1);                                 // r28

    int j = jv - jx, m = jx + jk;                               // set up f[0..m]
    for (int i = 0; i <= m; ++i, ++j) f[i] = (j < 0) ? zero : static_cast<float>(ipio2[j]);
    for (int i = 0; i <= jk; ++i) {                             // compute q[0..jk]
        float fw = zero;
        for (int k = 0; k <= jx; ++k) fw += x[k] * f[jx + i - k];
        q[i] = fw;
    }
    int jz = jk, n = 0, ih = 0;
    float z = 0.0f;
    for (;;) {
recompute:
        // distill q[] into iq[] in reverse order
        z = q[jz];
        {
            int i = 0;
            for (int jj = jz; jj > 0; --jj, ++i) {
                float fw = static_cast<float>(static_cast<int>(twon24 * z));
                iq[i] = static_cast<int>(z - two24 * fw);
                z = q[jj - 1] + fw;
            }
        }
        z = scalbnf_(z, q0);                                    // actual value of z
        z -= 8.0f * floorf_(z * sd(-0x7F24));                   // trim off integer >= 8
        n = static_cast<int>(z);
        z -= static_cast<float>(n);
        ih = 0;
        if (q0 > 0) {                                           // need iq[jz-1] to determine n
            const int i = iq[jz - 1] >> (8 - q0);
            n += i;
            iq[jz - 1] -= i << (8 - q0);
            ih = iq[jz - 1] >> (7 - q0);
        } else if (q0 == 0) {
            ih = iq[jz - 1] >> 8;
        } else if (z >= half) {
            ih = 2;
        }
        if (ih > 0) {                                           // q > 0.5
            n += 1;
            int carry = 0;
            for (int i = 0; i < jz; ++i) {                      // compute 1-q
                const int jj = iq[i];
                if (carry == 0) { if (jj != 0) { carry = 1; iq[i] = 0x100 - jj; } }
                else iq[i] = 0xFF - jj;
            }
            if (q0 > 0) {                                       // rare case: chance is 1 in 12
                if (q0 == 1) iq[jz - 1] &= 0x7F;
                else if (q0 == 2) iq[jz - 1] &= 0x3F;
            }
            if (ih == 2) {
                z = one - z;
                if (carry != 0) z -= scalbnf_(one, q0);
            }
        }
        if (z == zero) {                                        // check if recomputation is needed
            int jj = 0;
            for (int i = jz - 1; i >= jk; --i) jj |= iq[i];
            if (jj == 0) {                                      // need recomputation
                int k = 1;
                while (iq[jk - k] == 0) ++k;                    // k = no. of terms needed
                for (int i = jz + 1; i <= jz + k; ++i) {        // add q[jz+1] to q[jz+k]
                    f[jx + i] = static_cast<float>(ipio2[jv + i]);
                    float fw = zero;
                    for (int jj2 = 0; jj2 <= jx; ++jj2) fw += x[jj2] * f[jx + i - jj2];
                    q[i] = fw;
                }
                jz += k;
                goto recompute;
            }
        }
        break;
    }
    // chop off zero terms
    if (z == zero) {
        jz -= 1; q0 -= 8;
        while (iq[jz] == 0) { --jz; q0 -= 8; }
    } else {                                                    // break z into 8-bit if necessary
        z = scalbnf_(z, -q0);
        if (z >= two24 /* two8 = 256 */ ) {
            const float fw = static_cast<float>(static_cast<int>(twon24 * z));
            iq[jz] = static_cast<int>(z - two24 * fw);
            ++jz; q0 += 8;
            iq[jz] = static_cast<int>(fw);
        } else {
            iq[jz] = static_cast<int>(z);
        }
    }
    // convert integer "bit" chunk to floating-point value
    float fw = scalbnf_(one, q0);
    for (int i = jz; i >= 0; --i) { q[i] = fw * static_cast<float>(iq[i]); fw *= twon24; }
    // compute PIo2[0..jp]*q[jz..0]
    for (int i = jz; i >= 0; --i) {
        float s = zero;
        for (int k = 0; k <= jp && k <= jz - i; ++k) s += PIo2[k] * q[i + k];
        fq[jz - i] = s;
    }
    // compress fq[] into y[]
    switch (prec) {
    case 0: { float s = zero; for (int i = jz; i >= 0; --i) s += fq[i]; y[0] = (ih == 0) ? s : -s; break; }
    case 1:
    case 2: {
        float s = zero; for (int i = jz; i >= 0; --i) s += fq[i];
        y[0] = (ih == 0) ? s : -s;
        s = fq[0] - s; for (int i = 1; i <= jz; ++i) s += fq[i];
        y[1] = (ih == 0) ? s : -s;
        break; }
    case 3:
        for (int i = jz; i > 0; --i) { const float t = fq[i - 1] + fq[i]; fq[i] += fq[i - 1] - t; fq[i - 1] = t; }
        for (int i = jz; i > 1; --i) { const float t = fq[i - 1] + fq[i]; fq[i] += fq[i - 1] - t; fq[i - 1] = t; }
        { float s = zero; for (int i = jz; i >= 2; --i) s += fq[i];
          if (ih == 0) { y[0] = fq[0]; y[1] = fq[1]; y[2] = s; } else { y[0] = -fq[0]; y[1] = -fq[1]; y[2] = -s; } }
        break;
    }
    return n & 7;
}

// ---- func_80081760 : int __ieee754_rem_pio2f(float x, float *y)   (r3 = y, f1 = x ; returns n, y[0..1] = remainder)
//   pio2_1, pio2_1t, pio2_2, pio2_2t, pio2_3, pio2_3t, invpio2 and half in the small-data area (r13-0x7F6C.. -0x7F40); npio2_hw[32] table at r13-0x7058
int func_80081760(float x, float *y) {
    const uint32_t hx = fbits(x);
    const uint32_t ix = hx & 0x7FFFFFFFu;
    if (ix <= 0x3F490FD8u) { y[0] = x; y[1] = sd(-0x7F70); return 0; }              // |x| <= pi/4: no reduction
    if (ix < 0x4016CBE4u) {                                                           // |x| < 3pi/4: n = +-1
        const float pio2_1 = sd(-0x7F6C), pio2_1t = sd(-0x7F68), pio2_2 = sd(-0x7F64), pio2_2t = sd(-0x7F60);
        if (static_cast<int32_t>(hx) > 0) {
            float z = x - pio2_1;
            float t1, y1;
            if ((ix & 0xFFFFFFF0u) != 0x3FC90FD0u) { y1 = pio2_1t; }                // 24+24 bit pi OK
            else { z -= pio2_2; y1 = pio2_2t; }                                      // near pi/2: use 24+24+24 bit pi
            t1 = z - y1; y[0] = t1; y[1] = (z - t1) - y1;
            return 1;
        } else {
            float z = x + pio2_1; float y1;
            if ((ix & 0xFFFFFFF0u) != 0x3FC90FD0u) { y1 = pio2_1t; } else { z += pio2_2; y1 = pio2_2t; }
            const float t1 = z + y1; y[0] = t1; y[1] = (z - t1) + y1;
            return -1;
        }
    }
    if (ix <= 0x43490F80u) {                                                          // |x| <= 2^7 * (pi/2): medium size
        const float t = fabsf(x);
        int n = static_cast<int>(fmadds(t, sd(-0x7F5C), sd(-0x7F58)));                       // t*invpio2 + 0.5
        const float fn = static_cast<float>(n);
        float r = t - fn * sd(-0x7F6C);                                               // pio2_1
        float w = fn * sd(-0x7F68);                                                   // pio2_1t (1st round good to 40 bit)
        if (n < 32 && (ix & 0xFFFFFF00u) != reinterpret_cast<const uint32_t *>(0x802613A0u - 0x7058u)[n - 1]) {
            y[0] = r - w;
        } else {
            const uint32_t j = ix >> 23;
            y[0] = r - w;
            int i = static_cast<int>(j) - static_cast<int>((fbits(y[0]) >> 23) & 0xFFu);
            if (i > 8) {                                                              // 2nd iteration needed, good to 57 bits
                float t2 = r; w = fn * sd(-0x7F64); r = t2 - w; w = fmsubs(fn, sd(-0x7F60), (t2 - r) - w);
                y[0] = r - w;
                i = static_cast<int>(j) - static_cast<int>((fbits(y[0]) >> 23) & 0xFFu);
                if (i > 25) { t2 = r; w = fn * sd(-0x7F48); r = t2 - w; w = fmsubs(fn, sd(-0x7F44), (t2 - r) - w); y[0] = r - w; }   // 3rd iteration
            }
        }
        y[1] = (r - y[0]) - w;
        if (static_cast<int32_t>(hx) < 0) { y[0] = -y[0]; y[1] = -y[1]; return -n; }
        return n;
    }
    if (ix > 0x7F7FFFFFu) { y[0] = y[1] = x - x; return 0; }                          // Inf or NaN
    // all other (large) arguments: scale the exponent and call the kernel
    const int e0 = static_cast<int>(ix >> 23) - 134;                                   // e0 = ilogb(x) - 7
    float z = ffrom(ix - (static_cast<uint32_t>(e0) << 23));
    float tx[3];
    for (int i = 0; i < 2; ++i) { tx[i] = static_cast<float>(static_cast<int>(z)); z = (z - tx[i]) * sd(-0x7F40); }   // 2^8 scaling
    tx[2] = z;
    int nx = 3;
    while (tx[nx - 1] == sd(-0x7F70)) --nx;                                            // skip zero terms
    const int n = func_80081AB0(tx, y, e0, nx, 2, reinterpret_cast<const int32_t *>(0x802613A0u - 0x7370u));   // two_over_pi table
    if (static_cast<int32_t>(hx) < 0) { y[0] = -y[0]; y[1] = -y[1]; return -n; }
    return n;
}
}




