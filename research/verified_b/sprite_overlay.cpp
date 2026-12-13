// Full-screen overlay draw (0x800B5644, func_800B5644): when an overlay texture set is registered, builds a white, unrotated,
// full-screen sprite on the stack and draws it with the single-sprite quad code (own constant block, see 0x800B51BC).
#include <stdint.h>
extern "C" {

void func_800B4BB0(void);                       // begin sprite pass
void func_800BA3AC(void);                       // overlay projection setup
void func_800B4A48(int mode);                   // blend / TEV mode
void func_800B3FCC(void *tex);                  // untextured mode
void func_800A7970(void *tlut, uint32_t id);    // GXLoadTlut
void func_800A78E4(void *obj, uint32_t map);    // GXLoadTexObj
void func_800A5D74(uint32_t prim, uint32_t fmt, uint32_t n);   // GXBegin
float func_800B4B74(float y);                   // screen-space y flip
void func_800B4D64(void);                       // end sprite pass
void func_800B8AEC(void);                       // restore render state

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define B(p, off) (*(uint8_t *)((uint8_t *)(p) + (off)))
#define F(p, off) (*(float *)((uint8_t *)(p) + (off)))

#define gOverlay (*(uint8_t **)0x80188974u)
#define gOffX (*(float *)0x801886C8u)
#define gOffY (*(float *)0x801886CCu)
#define gScaleX (*(float *)0x801886D0u)
#define gScaleY (*(float *)0x801886D4u)
#define K_ZERO (*(float *)0x800F7E0Cu)
#define K_ONE (*(float *)0x800F7E10u)
#define K_EPS (*(float *)0x800F7E14u)
#define K_Z (*(float *)0x800F7E18u)

#define FIFO_F (*(volatile float *)0xCC008000u)
#define FIFO_B (*(volatile uint8_t *)0xCC008000u)

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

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

void func_800B5644(void) {
    uint8_t spr[0x4C] __attribute__((aligned(4)));
    uint8_t *e = spr;
    float ox, oy, sx, sy;
    uint8_t *t;
    uint8_t r, g, b, a;
    float left, top, right, bottom;
    float x0, y0, x1, y1, x2, y2, x3, y3;
    float cs, sn, acs, asn;

    if (!gOverlay) return;
    W(e, 0) = (uint32_t)gOverlay;
    W(e, 8) = 0;
    W(e, 4) = 0;
    W(e, 0x18) = 0xFF;
    F(e, 0x38) = K_ONE;
    F(e, 0x48) = K_ZERO;
    W(e, 0xC) = 0xFF;
    W(e, 0x10) = 0xFF;
    W(e, 0x14) = 0xFF;
    F(e, 0x1C) = K_ZERO;
    F(e, 0x20) = K_ZERO;
    F(e, 0x24) = K_ONE;
    F(e, 0x28) = K_ONE;
    F(e, 0x2C) = K_ZERO;
    F(e, 0x30) = K_ZERO;
    F(e, 0x34) = K_ONE;
    F(e, 0x3C) = K_ZERO;
    F(e, 0x40) = K_ZERO;
    F(e, 0x44) = K_ZERO;
    func_800B4BB0();
    func_800BA3AC();

    t = (uint8_t *)W(e, 0);
    ox = gOffX;
    oy = gOffY;
    sx = gScaleX;
    sy = gScaleY;
    if (!t || !W(t, 0x20)) {
        func_800B3FCC(0);
    } else {
        int bound2 = 0;
        uint32_t idx = W(W(t, 0x10) + W(e, 4) * 8, 4);
        uint8_t *hdr = (uint8_t *)W(W(t, 0x20) + idx * 12, 0);
        if (!hdr) {
            func_800B3FCC(0);
        } else {
            uint8_t *ex = (uint8_t *)W(hdr, 0x28);
            if (ex && (uint32_t)B(ex, 1) - 8 <= 1) {
                func_800A7970(ex + 0x10, 0);
                if (W(ex, 0x1C)) func_800A7970((uint8_t *)W(ex, 0x1C) + 0x3C, 1);
            }
            func_800A78E4(hdr + 4, 0);
            if (ex && W(ex, 0x1C)) {
                func_800A78E4((uint8_t *)W(ex, 0x1C) + 4, 1);
                bound2 = 1;
            }
        }
        if (bound2) func_800B4A48(5);
    }

    r = B(e, 0xF);
    g = B(e, 0x13);
    b = B(e, 0x17);
    a = B(e, 0x1B);
    func_800A5D74(0x80, 7, 4);

    {
        float one = K_ONE, zero = K_ZERO;
        int flip = 1;
        top = one - F(e, 0x34);
        left = one - F(e, 0x2C);
        right = one - F(e, 0x30);
        bottom = one - F(e, 0x38);
        if (top == zero && bottom == zero && left == one) flip = !(right == one);
        if (flip) {
            bottom = func_800B4B74(bottom);
            right = func_800B4B74(right);
        }
    }

    cs = F(e, 0x40);
    sn = F(e, 0x3C);
    acs = cs;
    if (cs < K_ZERO) acs = -cs;
    asn = sn;
    if (sn < K_ZERO) asn = -sn;
    if (acs < K_EPS && asn < K_EPS) {
        x1 = fmadds(left, sx, ox);
        y3 = fmadds(bottom, sy, oy);
        x0 = fmadds(top, sx, ox);
        y0 = fmadds(right, sy, oy);
        x2 = x1;
        y2 = y3;
        x3 = x0;
        y1 = y0;
    } else {
        float py = F(e, 0x48);
        float px;
        float dy0, dy1, dx0, dx1, nsn;
        float a0, a1, a2, a3, b0, b1, b2, b3;
        left = fmadds(left, sx, ox);
        bottom = fmadds(bottom, sy, oy);
        py = func_800B4B74(py);
        right = fmadds(right, sy, oy);
        py = fmadds(py, sy, oy);
        dy0 = bottom - py;
        px = fmadds(K_ONE - F(e, 0x44), sx, ox);
        dy1 = right - py;
        dx0 = left - px;
        top = fmadds(top, sx, ox);
        a0 = dy0 * cs;
        nsn = -sn;
        a1 = dx0 * sn;
        a2 = dy1 * cs;
        dx1 = top - px;
        b0 = dy0 * nsn;
        b1 = dx1 * sn;
        y1 = a1 + a2;
        b2 = dy1 * nsn;
        a3 = dx0 * cs;
        x1 = a3 + b2;
        b3 = dx1 * cs;
        {
            float t7 = b1 + a2;
            float t13 = b3 + b2;
            float t10 = b1 + a0;
            float t11 = a3 + b0;
            float t6 = a1 + a0;
            float t0 = b3 + b0;
            y3 = t10 + py;
            y0 = t7 + py;
            y1 = y1 + py;
            x3 = t0 + px;
            x0 = t13 + px;
            x1 = x1 + px;
            x2 = t11 + px;
            y2 = t6 + py;
        }
    }

    vtx(x0, y0, K_Z, r, g, b, a, F(e, 0x24), F(e, 0x20));
    vtx(x1, y1, K_Z, r, g, b, a, F(e, 0x1C), F(e, 0x20));
    vtx(x2, y2, K_Z, r, g, b, a, F(e, 0x1C), F(e, 0x28));
    vtx(x3, y3, K_Z, r, g, b, a, F(e, 0x24), F(e, 0x28));
    func_800B4D64();
    func_800B8AEC();
}
}
