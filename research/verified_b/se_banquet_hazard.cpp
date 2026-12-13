// Banquet special event hazard: object test (0x80065E84) and hazard position (0x80066258).
// The object test first pushes objects off the long table (when the table is active, +0x30B0), then reports a hit
// when the object (radius +4, position +8) touches the hazard: a sphere around +0x30F4 (state 3: radius +0x3110)
// or the swept segment +0x30DC .. +0x30E8 during the first frames of the throw (+0x30D8).
// The position follows a curve for the first 100 frames, then blends towards the end point up to frame 160, and is
// nudged towards the camera.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F5000u + (off))

extern "C" {
int func_8003BEC4(uint32_t player, float *pos, int a, int b, int c, float x, float y);
void func_800037F8(float *v);                                          // normalise
void func_80043EE8(uint32_t player, float *push);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" int func_80065E84(uint8_t *self, uint8_t *obj) {
    struct {
        float v[3];
        float pad;
        float d[3];
    } f;
    float z = F(obj + 0x10), lim = K(0x9B0);
    int push = 0;
    if (z < lim) {
        if (z > F(obj + 8))
            push = 1;
    }
    if (!push && z > lim && z + F(obj + 8) < K(0x9B4))
        push = 1;
    if (push) {
        for (int k = 0; k < 3; k++)
            *(volatile uint32_t *)&f.v[k] = W(0x800F59A4u + k * 4);
        if (F(obj + 0x10) < K(0x9B8))
            f.v[2] = K(0x9BC);
        if (W(self + 0x30B0) != 0 &&
            func_8003BEC4(MGR + B(obj) * 0xB400 - 0xA5A4, f.v, 0, 0, 0, K(0x9C0), K(0x9C4)) == 0) {
            for (int k = 0; k < 3; k++)
                *(volatile uint32_t *)&f.d[k] = W(obj + 8 + k * 4);
            float up = K(0x9C4);
            float dx = f.d[0] - f.v[0];
            f.d[1] = up;
            float dz = f.d[2] - f.v[2];
            f.d[0] = dx;
            f.d[2] = dz;
            func_800037F8(f.d);
            float k1 = K(0x9C8);
            f.d[0] = f.d[0] * k1;
            f.d[2] = f.d[2] * k1;
            f.d[1] = K(0x9CC);
            func_80043EE8(MGR + B(obj) * 0xB400 - 0xAEE0, f.d);
        }
    }
    uint8_t s = B(self + 0x30D4);
    if (s == 0)
        return 0;
    if (!(W(self + 0x30D8) > 3) && s != 4)
        return 0;
    if (s == 3 && F(obj + 0xC) > K(0x9B8))
        return 0;
    float dy = F(obj + 0xC) - F(self + 0x30F8);
    float dx = F(obj + 8) - F(self + 0x30F4);
    float dz = F(obj + 0x10) - F(self + 0x30FC);
    float r = F(obj + 4);
    float d2 = fmadds(dz, dz, fmadds(dx, dx, dy * dy)) - r * r;
    f.v[0] = dx;
    f.v[1] = dy;
    f.v[2] = dz;
    float hr;
    if (B(self + 0x30D4) == 3) {
        float s3 = F(self + 0x3110);
        hr = s3 * s3;
    } else {
        hr = K(0x9D0);
    }
    if (d2 - hr <= K(0x9C4))
        return 1;
    s = B(self + 0x30D4);
    if (s == 3 && W(self + 0x30D8) > 0x63)
        return 0;
    if (s <= 2 && W(self + 0x30D8) > 0x4B)
        return 0;
    for (int k = 0; k < 3; k++)
        *(volatile uint32_t *)&f.v[k] = W(self + 0x30E8 + k * 4);
    float ay = F(self + 0x30E0), py = F(obj + 0xC), ax = F(self + 0x30DC);
    float wy = py - ay, ey = f.v[1] - ay;
    float px = F(obj + 8);
    float az = F(self + 0x30E4), pz = F(obj + 0x10);
    float wx = px - ax, ex = f.v[0] - ax;
    float wz = pz - az, ez = f.v[2] - az;
    float t = fmadds(ez, wz, fmadds(ex, wx, ey * wy));
    f.v[0] = ex;
    f.v[1] = ey;
    f.v[2] = ez;
    float dist;
    if (t <= K(0x9C4)) {
        dist = fmadds(wz, wz, fmadds(wx, wx, wy * wy));
    } else {
        float len = fmadds(ez, ez, fmadds(ex, ex, ey * ey));
        if (t >= len)
            return 0;
        t = t / len;
        float cy = fmadds(t, ey, ay) - py;
        float cx = fmadds(t, ex, ax) - px;
        f.v[1] = cy;
        float cz = fmadds(t, ez, az) - pz;
        f.v[0] = cx;
        f.v[2] = cz;
        dist = fmadds(cz, cz, fmadds(cx, cx, cy * cy));
    }
    r = F(obj + 4);
    dist = dist - r * r;
    if (B(self + 0x30D4) == 3)
        hr = K(0x9D4);
    return dist - hr <= K(0x9C4);
}

extern "C" void func_80066258(uint8_t *self, uint32_t idx, float *out) {
    struct {
        float tmp[3];
        float pad;
        float d[3];
    } f;
    for (int k = 0; k < 3; k++)
        *(volatile uint32_t *)&f.tmp[k] = W(0x800F59D8u + k * 4);
    if (idx <= 7) {
        for (int k = 0; k < 3; k++)
            ((volatile uint32_t *)out)[k] = W(0x80183140u + k * 4);
    } else {
        uint32_t t = W(self + 0x30D8);
        if (t <= 0x63) {
            float g = ((float)t - K(0x9F0)) / K(0x9F4);
            float u = K(0x9F8) - g;
            out[1] = K(0xA08);
            float zc = fmadds(u, K(0xA10) - u * K(0xA0C), K(0xA14));
            float xc = fmadds(u, K(0xA00) - u * K(0x9FC), K(0xA04));
            out[0] = xc;
            out[2] = K(0xA18) - zc;
        } else if (t <= 0x9F) {
            float g = (K(0xA1C) - (float)t) / K(0xA20);
            float u = K(0x9F8) - g;
            out[0] = fmadds(F(0x80183164u), g, f.tmp[0] * u);
            out[1] = fmadds(F(0x80183168u), g, f.tmp[1] * u);
            out[2] = fmadds(F(0x8018316Cu), g, f.tmp[2] * u);
        }
    }
    out[1] = out[1] + K(0xA24);
    for (int k = 0; k < 3; k++)
        *(volatile uint32_t *)&f.d[k] = ((volatile uint32_t *)out)[k];
    uint32_t cam = W(MGR + 0x2D878);
    f.d[1] = K(0xA28);
    f.d[0] = f.d[0] - F(cam + 0x2F8);
    f.d[2] = f.d[2] - F(W(MGR + 0x2D878) + 0x300);
    func_800037F8(f.d);
    float k = K(0x9F0);
    out[0] = fmadds(f.d[0], k, out[0]);
    out[2] = fmadds(f.d[2], k, out[2]);
}
