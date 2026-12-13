// Csfx::UpdateEffects (0x800556EC). Per active player: an electrocution timer (+0x78) that on expiry plays the two
// recovery sounds and restores the player's colour (0x8003E8E0 / 0x8003E86C on +0x8D20); a spin (+0xA0 / +0xA4
// per player, 8 bytes apart, while the player state +0xB88C is 1) whose speed eases back toward zero; and a timed
// breath sequence (+8 flag, +0x18 tick): at ticks 1 / 81, 25 / 105 and 50 / 130 a breath puff of kind 0 / 1 / 2 is
// spawned in front of the player's head (0x8004DFCC 0x2C, laid out across the camera's view), at tick 40 a sound
// plays, every 20 ticks the player's breath animation toggles (0x8003C168 on +0xE5C) and at tick 160 the sequence
// ends. Then the ambient emitter (+0x1C ticks) spawns a puff every 20 ticks at a random spot of one of its two
// boxes and its oscillator (+0x5C / +0x60) bounces between -3 and 3; in arena 7 the decoration model (name
// 0x800F4FCC) is rotated by the oscillator; finally the effect lists are processed (0x800BB340).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(a) F(0x800F0000u + (a))

extern "C" {
void func_8004DFCC(uint8_t *self, int id, void *pos, int player, int a, int b, void *pos2, float vol);
void func_8003E8E0(uint32_t colour, void *rgb, int mode);
void func_8003E86C(uint32_t colour, void *a, void *b);
void func_8003C168(uint32_t anim, int on);
void func_800038C0(float *out, float *a, float *b);             // cross product
void func_800037F8(float *v);                                   // normalise
uint32_t func_80004C18(uint32_t lo, uint32_t hi);               // random in range
float func_80004B70(void);                                      // random 0..1
float func_800813EC(float a);                                   // cosf
float func_800814EC(float a);                                   // sinf
uint32_t func_800B6CC8(uint32_t scene, const char *name);
void func_800BB340(void *a, void *b);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline void copy3(volatile float *dst, uint32_t src) {
    volatile uint32_t *d = (volatile uint32_t *)dst;
    d[0] = W(src);
    d[1] = W(src + 4);
    d[2] = W(src + 8);
}

extern "C" void func_800556EC(uint8_t *self) {
    uint32_t s = (uint32_t)self;
    float pos[3], tmp[3], view[3], side[3], ref[3], left[3];
    volatile float *P = pos, *T = tmp, *V = view, *S = side, *R = ref, *L = left;
    float frames = K(0x4FE4), puff = K(0x4FF0);
    for (uint8_t p = 0; p < B(MGR + 0x2D874); p++) {
        uint32_t po = p * 0xB400;
        if (W(MGR + po + 0xB8A8) == 0)
            continue;
        uint8_t t = B(s + 0x78 + p);
        if (t != 0) {
            t--;
            B(s + 0x78 + p) = t;
            if (t == 0) {
                func_8004DFCC(self, 0x29, 0, p, 0, 0, 0, K(0x4FD4));
                func_8004DFCC(self, 0x2A, 0, p, 0, 0, 0, K(0x4FD4));
                copy3(P, 0x800F4FA8u);
                copy3(T, 0x800F4FB4u);
                func_8003E8E0(MGR + po + 0x8D20, (void *)P, 2);
                func_8003E86C(MGR + po + 0x8D20, (void *)P, (void *)T);
            }
        }
        if (B(MGR + p * 0xB400 + 0xB88C) == 1) {
            uint32_t a4 = s + 0xA4 + p * 8, a0 = s + 0xA0 + p * 8;
            float k = K(0x4FD4);
            float v = F(a4);
            if (v > k)
                k = K(0x4FD8);
            else if (v < k)
                k = K(0x4FDC);
            float d = (K(0x4FE0) - F(a0)) / frames;
            float nv = F(a4) + (k + d);
            F(a4) = nv;
            F(a0) = F(a0) + nv;
        }
        if (W(s + 8 + p * 4) == 0)
            continue;
        uint8_t c = B(s + 0x18 + p) + 1;
        B(s + 0x18 + p) = c;
        int send = 0, kind = 0;
        uint32_t head = MGR + p * 0xB400 + 0xB4F4;
        if (c == 1 || c == 0x51) {
            send = 1;
            copy3(P, head);
            P[1] = fmadds(F(head - 4), K(0x4FE8), P[1]);
        } else if (c == 0x19 || c == 0x69) {
            send = 1;
            kind = 1;
            copy3(P, head);
            float m = F(head - 4) * K(0x4FEC);
            P[1] = P[1] + m / frames;
        } else if (c == 0x32 || c == 0x82) {
            send = 1;
            kind = 2;
            copy3(P, head);
            float m = F(head - 4) * frames;
            P[1] = P[1] - m / puff;
        } else if (c == 0xA0) {
            W(s + 8 + p * 4) = kind;
            func_8003C168(MGR + p * 0xB400 + 0xE5C, 0);
        }
        if (send) {
            uint32_t cam = W(MGR + 0x2D878);
            copy3(V, cam + 0x2F8);
            copy3(L, 0x800F4FC0u);
            V[0] = V[0] - P[0];
            V[1] = V[1] - P[1];
            V[2] = V[2] - P[2];
            func_800038C0((float *)S, (float *)V, (float *)L);
            func_800037F8((float *)S);
            func_800037F8((float *)V);
            float dx = V[0] * puff, dy = V[1] * puff, dz = V[2] * puff;
            float sx = S[0] * puff, sy = S[1] * puff, sz = S[2] * puff;
            float qx = P[0] + dx, qy = P[1] + dy, qz = P[2] + dz;
            S[0] = sx;
            R[0] = qx - sx;
            S[1] = sy;
            R[1] = qy - sy;
            R[2] = qz - sz;
            L[0] = qx + sx;
            L[1] = qy + sy;
            L[2] = qz + sz;
            S[2] = sz;
            V[0] = dx;
            V[1] = dy;
            V[2] = dz;
            func_8004DFCC(self, 0x2C, (void *)L, p, 0, kind, (void *)R, K(0x4FD4));
        }
        if (B(s + 0x18 + p) == 0x28)
            func_8004DFCC(self, 0x2D, 0, p, 0, 0, 0, K(0x4FD4));
        uint8_t m = B(s + 0x18 + p) % 20;
        if (m == 1)
            func_8003C168(MGR + p * 0xB400 + 0xE5C, 1);
        else if (m == 0xB)
            func_8003C168(MGR + p * 0xB400 + 0xE5C, 0);
    }
    uint16_t n = H(s + 0x1C);
    if (n == 0)
        goto decor;
    if ((uint16_t)(n % 20) == 0) {
        copy3(P, s + 0x20);
        copy3(T, s + 0x20);
        uint8_t k28 = func_80004C18(0, 2);
        uint8_t which = func_80004C18(0, 1);
        float r1 = func_80004B70();
        float r2 = func_80004B70();
        if (which == 0) {
            P[0] = P[0] + F(s + 0x2C);
            P[1] = P[1] + F(s + 0x30);
            P[2] = P[2] + F(s + 0x34);
        } else {
            T[0] = T[0] + F(s + 0x2C);
            T[1] = T[1] + F(s + 0x30);
            T[2] = T[2] + F(s + 0x34);
        }
        float ex = F(s + 0x44), ey = F(s + 0x48), ez = F(s + 0x4C);
        float ax = fmadds(ex, r1, P[0]), ay = fmadds(ey, r1, P[1]), az = fmadds(ez, r1, P[2]);
        float bx = fmadds(ex, r2, T[0]), by = fmadds(ey, r2, T[1]), bz = fmadds(ez, r2, T[2]);
        P[0] = ax;
        P[1] = ay;
        P[2] = az;
        T[0] = bx;
        T[1] = by;
        T[2] = bz;
        func_8004DFCC(self, 0x2C, (void *)P, 0, 0, k28, (void *)T, K(0x4FD4));
    }
    {
        float v = F(s + 0x5C) + F(s + 0x60);
        F(s + 0x5C) = v;
        if (v > K(0x4FE4))
            F(s + 0x60) = K(0x4FF4);
        else if (v < K(0x4FF8))
            F(s + 0x60) = K(0x4FE0);
        H(s + 0x1C) = H(s + 0x1C) - 1;
    }
decor:
    if (B(W(MGR + 0x518) + 0x5BD) == 7) {
        float div = K(0x4FFC), pi = K(0x5000);
        float co = func_800813EC(F(s + 0x5C) / div * pi);
        float si = func_800814EC(F(s + 0x5C) / div * pi);
        uint32_t idx = func_800B6CC8(W(MGR + 0x2D87C) + 0x20A4, (const char *)0x800F4FCCu);
        uint32_t g = W(W(MGR + 0x2D87C) + 0x20AC) + idx * 0x9C;
        float sc = F(W(g) + 0x2C);
        float ss = si * sc;
        F(g + 0x10) = sc;
        float cc = co * sc;
        F(g + 0x28) = ss;
        F(g + 0x38) = cc;
        F(g + 0x34) = -ss;
        F(g + 0x24) = cc;
    }
    func_800BB340((void *)0x800566A0u, (void *)0x8005ADACu);
}
