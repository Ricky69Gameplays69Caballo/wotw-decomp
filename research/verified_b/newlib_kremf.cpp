// newlib math/kf_rem_pio2.c: __kernel_rem_pio2f (0x80081AB0, func_80081AB0). Multi-precision reduction of a large float
// argument modulo pi/2, in 8-bit chunks: x[0..nx-1] are the argument's chunks, e0 its exponent, ipio2 the chunks of 2/pi;
// returns the quadrant (n & 7) and the reduced value in y[0..prec]. The three dot products were fused (fmadds) by GCC.
#include <stdint.h>
extern "C" {

float func_800823FC(float x, int n);                // scalbnf
float func_80082334(float x);                       // floorf

#define SDA(off) ((const void *)(0x802613A0u - (off)))
#define INIT_JK ((const int32_t *)SDA(0x6FB0))       // {4, 7, 9}
#define PIO2 ((const float *)SDA(0x6FA4))
#define K(off) (*(const float *)SDA(off))
#define ZERO K(0x7F30)
#define TWON8 K(0x7F2C)
#define TWO8 K(0x7F28)
#define ONE K(0x7F18)

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

int func_80081AB0(float *x, float *y, int e0, int nx, int prec, const int32_t *ipio2) {
    int32_t jz, jx, jv, jp, jk, carry, n, iq[20], i, j, k, m, q0, ih;
    float z, fw, f[20], fq[20], q[20];

    jk = INIT_JK[prec];
    jp = jk;
    jx = nx - 1;
    jv = (e0 - 3) / 8;
    if (jv < 0) jv = 0;
    q0 = e0 - 8 * (jv + 1);

    j = jv - jx;
    m = jx + jk;
    for (i = 0; i <= m; i++, j++) f[i] = (j < 0) ? ZERO : (float)ipio2[j];

    for (i = 0; i <= jk; i++) {
        for (j = 0, fw = ZERO; j <= jx; j++) fw = fmadds(x[j], f[jx + i - j], fw);
        q[i] = fw;
    }

    jz = jk;
recompute:
    for (i = 0, j = jz, z = q[jz]; j > 0; i++, j--) {
        fw = (float)((int32_t)(TWON8 * z));
        iq[i] = (int32_t)(z - TWO8 * fw);
        z = q[j - 1] + fw;
    }

    z = func_800823FC(z, (int)q0);
    z -= K(0x7F20) * func_80082334(z * K(0x7F24));
    n = (int32_t)z;
    z -= (float)n;
    ih = 0;
    if (q0 > 0) {
        i = (iq[jz - 1] >> (8 - q0));
        n += i;
        iq[jz - 1] -= i << (8 - q0);
        ih = iq[jz - 1] >> (7 - q0);
    } else if (q0 == 0) {
        ih = iq[jz - 1] >> 8;
    } else if (z >= K(0x7F1C)) {
        ih = 2;
    }

    if (ih > 0) {
        n += 1;
        carry = 0;
        for (i = 0; i < jz; i++) {
            j = iq[i];
            if (carry == 0) {
                if (j != 0) {
                    carry = 1;
                    iq[i] = 0x100 - j;
                }
            } else {
                iq[i] = 0xff - j;
            }
        }
        if (q0 > 0) {
            switch (q0) {
            case 1:
                iq[jz - 1] &= 0x7f;
                break;
            case 2:
                iq[jz - 1] &= 0x3f;
                break;
            }
        }
        if (ih == 2) {
            z = ONE - z;
            if (carry != 0) z -= func_800823FC(ONE, (int)q0);
        }
    }

    if (z == ZERO) {
        j = 0;
        for (i = jz - 1; i >= jk; i--) j |= iq[i];
        if (j == 0) {
            for (k = 1; iq[jk - k] == 0; k++);
            for (i = jz + 1; i <= jz + k; i++) {
                f[jx + i] = (float)ipio2[jv + i];
                for (j = 0, fw = ZERO; j <= jx; j++) fw = fmadds(x[j], f[jx + i - j], fw);
                q[i] = fw;
            }
            jz += k;
            goto recompute;
        }
    }

    if (z == ZERO) {
        jz -= 1;
        q0 -= 8;
        while (iq[jz] == 0) {
            jz--;
            q0 -= 8;
        }
    } else {
        z = func_800823FC(z, -(int)q0);
        if (z >= TWO8) {
            fw = (float)((int32_t)(TWON8 * z));
            iq[jz] = (int32_t)(z - TWO8 * fw);
            jz += 1;
            q0 += 8;
            iq[jz] = (int32_t)fw;
        } else {
            iq[jz] = (int32_t)z;
        }
    }

    fw = func_800823FC(ONE, (int)q0);
    for (i = jz; i >= 0; i--) {
        q[i] = fw * (float)iq[i];
        fw *= TWON8;
    }

    for (i = jz; i >= 0; i--) {
        for (fw = ZERO, k = 0; k <= jp && k <= jz - i; k++) fw = fmadds(PIO2[k], q[i + k], fw);
        fq[jz - i] = fw;
    }

    switch (prec) {
    case 0:
        fw = ZERO;
        for (i = jz; i >= 0; i--) fw += fq[i];
        y[0] = (ih == 0) ? fw : -fw;
        break;
    case 1:
    case 2:
        fw = ZERO;
        for (i = jz; i >= 0; i--) fw += fq[i];
        y[0] = (ih == 0) ? fw : -fw;
        fw = fq[0] - fw;
        for (i = 1; i <= jz; i++) fw += fq[i];
        y[1] = (ih == 0) ? fw : -fw;
        break;
    case 3:
        for (i = jz; i > 0; i--) {
            fw = fq[i - 1] + fq[i];
            fq[i] += fq[i - 1] - fw;
            fq[i - 1] = fw;
        }
        for (i = jz; i > 1; i--) {
            fw = fq[i - 1] + fq[i];
            fq[i] += fq[i - 1] - fw;
            fq[i - 1] = fw;
        }
        for (fw = ZERO, i = jz; i >= 2; i--) fw += fq[i];
        if (ih == 0) {
            y[0] = fq[0];
            y[1] = fq[1];
            y[2] = fw;
        } else {
            y[0] = -fq[0];
            y[1] = -fq[1];
            y[2] = -fw;
        }
    }
    return n & 7;
}
}
