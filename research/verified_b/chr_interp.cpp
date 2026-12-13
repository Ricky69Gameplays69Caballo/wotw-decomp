// CHR_FrameInterpolate (0x800AF534): blends two keyframes of 7 x s16 per joint (quaternion xyzw + position xyz). Quaternions take the
// shorter arc (the first one is negated when the dot product is negative); positions are only blended when both share the same
// 0xC000 range bits. The root translation (three floats) is blended too, and the result is marked as a single resolved frame.
#include <stdint.h>
extern "C" {

void *func_800827D0(void *dst, const void *src, uint32_t n);   // memcpy

struct CHRFrame {
    int16_t *a;          // +0x00 frame A joints (7 x s16 each)
    int16_t *b;          // +0x04 frame B joints, NULL when not blending
    float rootA[3];      // +0x08
    float rootB[3];      // +0x14
    float t;             // +0x20 blend factor
    uint16_t count;      // +0x24 joint count
};

#define K_MIN_T (*(float *)0x800F798Cu)
#define K_ZERO (*(float *)0x800F7990u)
#define K_QSCALE (*(float *)0x800F79A0u)

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

void CHR_FrameInterpolate(CHRFrame *dst, CHRFrame *src) {
    uint16_t i;

    if (src->b == 0 || !(src->t >= K_MIN_T)) {
        dst->b = 0;
        dst->t = K_ZERO;
        dst->count = src->count;
        if (src->a != dst->a) func_800827D0(dst->a, src->a, src->count * 14);
        if (src != dst) {                                  // root copied as raw words
            uint32_t *s = (uint32_t *)src->rootA, *d = (uint32_t *)dst->rootA;
            uint32_t r0 = s[0], r2 = s[2], r1 = s[1];
            d[0] = r0;
            d[2] = r2;
            d[1] = r1;
        }
        return;
    }

    for (i = 0; i < src->count; i++) {
        int16_t *a = src->a + i * 7;
        int16_t *b = src->b + i * 7;
        float fa0 = (float)a[0];
        float dot = fmadds(fa0 * K_QSCALE, (float)b[0] * K_QSCALE, ((float)a[1] * K_QSCALE) * ((float)b[1] * K_QSCALE));
        dot = dot + fmadds((float)a[2] * K_QSCALE, (float)b[2] * K_QSCALE, ((float)a[3] * K_QSCALE) * ((float)b[3] * K_QSCALE));
        if (dot < K_ZERO) {
            int k;
            for (k = 0; k < 4; k++) {
                int na = -a[k];
                (dst->a + i * 7)[k] = (int16_t)(int)fmadds((float)(b[k] - na), src->t, (float)na);
            }
        } else {
            int k;
            (dst->a + i * 7)[0] = (int16_t)(int)fmadds((float)(b[0] - a[0]), src->t, fa0);
            for (k = 1; k < 4; k++)
                (dst->a + i * 7)[k] = (int16_t)(int)fmadds((float)(b[k] - a[k]), src->t, (float)a[k]);
        }
        if ((((uint16_t)a[4] ^ (uint16_t)b[4]) & 0xC000) == 0) {
            int k;
            for (k = 4; k < 7; k++)
                (dst->a + i * 7)[k] = (int16_t)(int)fmadds((float)(b[k] - a[k]), src->t, (float)a[k]);
        } else {
            (dst->a + i * 7)[4] = a[4];
            (dst->a + i * 7)[5] = a[5];
            (dst->a + i * 7)[6] = a[6];
        }
    }

    dst->rootA[0] = fmadds(src->rootB[0] - src->rootA[0], src->t, src->rootA[0]);
    dst->rootA[1] = fmadds(src->rootB[1] - src->rootA[1], src->t, src->rootA[1]);
    dst->rootA[2] = fmadds(src->rootB[2] - src->rootA[2], src->t, src->rootA[2]);
    dst->b = 0;
    dst->t = K_ZERO;
    dst->count = src->count;
}
}
