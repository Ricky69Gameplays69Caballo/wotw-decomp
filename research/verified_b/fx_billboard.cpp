// Particle billboard pass (0x800BB464, func_800BB464): sets up additive, unlit, untransformed GX state, then for every live
// emitter binds its texture and streams one camera-facing quad per particle (size scaled by 1/fov along the camera right and
// up axes taken from cam) straight into the GX FIFO; dead emitters are released on the way.
#include <stdint.h>
extern "C" {

void func_800AA2E4(uint32_t type, void *color, float a, float b, float c, float d);   // GXSetFog
void func_800A6FD4(uint32_t n);
void func_800A558C(uint32_t n);
void func_800A8A48(uint32_t n);
void func_800AA62C(uint32_t a, uint32_t b, uint32_t c, uint32_t d);
void func_800AA6D8(uint32_t a, uint32_t b, uint32_t c);
void func_800A8388(uint32_t a, uint32_t b);
void func_800A7010(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f, uint32_t g);
void func_800A5F94(uint32_t mode);
void func_800B7B1C(float *m);                                     // identity
void func_800B8D34(const float *m);                               // load model-view
void func_800AA70C(uint32_t enable);
void func_800A87DC(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e);
void func_800A4A40(void);                                         // GXClearVtxDesc
void func_800A41B8(uint32_t attr, uint32_t type);                 // GXSetVtxDesc
void func_800A4A78(uint32_t fmt, uint32_t attr, uint32_t cnt, uint32_t type, uint32_t frac);
void func_800BAF00(uint32_t index);                               // release emitter
void func_800B3FCC(void *tex);
void func_800A7970(void *tlut, uint32_t id);
void func_800A78E4(void *obj, uint32_t map);
void func_800A5D74(uint32_t prim, uint32_t fmt, uint32_t n);

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define B(p, off) (*(uint8_t *)((uint8_t *)(p) + (off)))
#define F(p, off) (*(float *)((uint8_t *)(p) + (off)))
#define G ((uint8_t *)0x801F7D64u)
#define gFxEnabled (*(uint32_t *)0x80188978u)
#define gFov (*(float *)0x80188840u)

#define FIFO_F (*(volatile float *)0xCC008000u)
#define FIFO_B (*(volatile uint8_t *)0xCC008000u)

static inline void vtx(float x, float y, float z, uint8_t r, uint8_t g, uint8_t b, uint8_t a, float s, float t) {
    FIFO_F = x;
    FIFO_F = y;
    FIFO_F = z;
    FIFO_B = r;
    FIFO_B = g;
    FIFO_B = b;
    FIFO_B = a;
    FIFO_F = s;
    FIFO_F = t;
}

void func_800BB464(const float *cam) {
    uint32_t junk;
    uint32_t color;
    float mtx[16];
    float fog, inv;
    uint32_t i;

    __asm__ volatile("mr %0, 11" : "=r"(junk));          // the original passes an unset register as the fog colour
    if (!gFxEnabled) return;
    if (!W(G, 0x20)) return;
    color = junk;
    fog = *(float *)0x800F852Cu;
    func_800AA2E4(0, &color, fog, fog, fog, fog);
    func_800A6FD4(1);
    func_800A558C(1);
    func_800A8A48(1);
    func_800AA62C(1, 4, 5, 0);
    func_800AA6D8(1, 3, 0);
    func_800A8388(0, 0);
    func_800A7010(4, 0, 1, 1, 0, 0, 2);
    func_800A5F94(0);
    func_800B7B1C(mtx);
    func_800B8D34(mtx);
    func_800AA70C(0);
    func_800A87DC(4, 0, 0, 4, 0);
    func_800A4A40();
    func_800A41B8(9, 1);
    func_800A41B8(0xB, 1);
    func_800A41B8(0xD, 1);
    func_800A4A78(6, 9, 1, 4, 0);
    func_800A4A78(6, 0xB, 1, 5, 0);
    func_800A4A78(6, 0xD, 1, 4, 0);
    inv = *(float *)0x800F8530u / gFov;

    for (i = 0; i < W(G, 0x20); i++) {
        uint8_t *e = (uint8_t *)W(G, 0x1C) + i * 32;
        uint8_t *t, *hdr, *q;
        uint32_t n, idx;
        float rx, ry, rz, ux, uy, uz, su, sv, ou, ov;

        if (B(e, 0x1F) == 0) {
            func_800BAF00(i & 0xFFFF);
            i--;
            continue;
        }
        t = (uint8_t *)W(e, 8);
        idx = W(W(t, 0x10) + W(e, 4) * 8, 4);
        hdr = (uint8_t *)W(W(t, 0x20) + idx * 12, 0);
        if (!hdr) {
            func_800B3FCC(0);
        } else {
            uint8_t *ex = (uint8_t *)W(hdr, 0x28);
            if (ex && (uint32_t)B(ex, 1) - 8 <= 1) {
                func_800A7970(ex + 0x10, 0);
                if (W(ex, 0x1C)) func_800A7970((uint8_t *)W(ex, 0x1C) + 0x3C, 1);
            }
            func_800A78E4(hdr + 4, 0);
            if (ex && W(ex, 0x1C)) func_800A78E4((uint8_t *)W(ex, 0x1C) + 4, 1);
        }

        n = B(e, 0x1E);
        q = (uint8_t *)W(G, 0x18) + H(e, 0x1C) * 0x1C;
        rx = cam[0];
        ry = cam[4];
        rz = cam[8];
        ux = cam[1];
        uy = cam[5];
        uz = cam[9];
        su = F(e, 0xC);
        sv = F(e, 0x10);
        ou = F(e, 0x14);
        ov = F(e, 0x18);
        func_800A5D74(0x80, 6, n << 2);
        for (; n; n--, q += 0x1C) {
            float s = F(q, 0xC) * inv;
            float ax = rx * s, bx = ux * s, ay = ry * s, by = uy * s, az = rz * s, bz = uz * s;
            float x = F(q, 0), y = F(q, 4), z = F(q, 8);
            uint8_t c0 = B(q, 0x18), c1 = B(q, 0x19), c2 = B(q, 0x1A), c3 = B(q, 0x1B);
            float u = F(q, 0x10) * su;
            float v = F(q, 0x14) * sv;
            float u1 = u + ou;
            float v1 = v + ov;
            float lx = x - ax, ly = y - ay, lz = z - az;
            float hx = x + ax, hy = y + ay, hz = z + az;
            vtx(lx - bx, ly - by, lz - bz, c0, c1, c2, c3, u1, v1);
            vtx(lx + bx, ly + by, lz + bz, c0, c1, c2, c3, u1, v);
            vtx(hx + bx, hy + by, hz + bz, c0, c1, c2, c3, u, v);
            vtx(hx - bx, hy - by, hz - bz, c0, c1, c2, c3, u, v1);
        }
    }
    func_800AA70C(1);
    func_800A87DC(7, 0, 0, 7, 0);
}
}
