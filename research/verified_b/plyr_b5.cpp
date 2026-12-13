// CPlayer methods from PLYR_Main.cpp: the per-frame model / shadow height update 0x800427DC (highest joint, smoothed
// shadow scale +0x494, double-buffered model matrix +0x80), the sorted target list builder 0x80043FB0 (other active
// players by distance into +0xB394.., count +0xB392) and the knock-back reaction 0x800447FC.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define D(a) (*(volatile double *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_8004664C(uint32_t obj);
void func_8003B720(uint32_t anim);
void func_80079B5C(uint32_t trail, int a, float f);
void func_8003D6F8(uint32_t shadow, uint32_t mtx);
void func_8003CFF8(uint32_t list, uint8_t *self, uint32_t mtx);
float func_8000445C(uint32_t a, uint32_t b);
int func_8002C234(uint32_t camera, uint32_t pos);
void func_80047590(uint32_t fx, int a, float f);
void func_80046FC4(uint32_t fx);

static inline float u2f(uint32_t v, uint32_t bias) {
    union {
        uint64_t u;
        double d;
    } c;
    c.u = 0x4330000000000000ull | v;
    return (float)(c.d - D(bias));
}

void func_800427DC(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    uint32_t w = W(p + 0xB3E0);
    if (w & 1)
        goto tail;
    if (B(p + 0xB383) == 7 && (int16_t)H(p + 0xB3E6) != 0)
        goto tail;
    if (w & 0x40) {
        func_8004664C(p + 0x882C);
        goto models;
    }
    if (!(w & 0x80000))
        func_8003B720(p + 0x93C);
    {
        uint32_t w2 = W(p + 0xB3E0);
        if (w2 & 0x40000)
            goto models;
        uint32_t m = MGR;
        if (W(m + 0x2D8CC) != 0)
            goto models;
        float top = F(p + 0x124);
        float target = F(0x800F46ACu);
        float head = top;
        float joint = F(p + 0x140);
        float scale = F(p + 0x494);
        if (!(w2 & 0x2000) && (W(m + 0x2D89C) == 0 || B(W(m + 0x518) + 0x5BD) != 9)) {
            uint32_t ref = W(p + 0x129C);
            scale = F(p + 0x494);
            for (int i = 0; i < 4; i++) {
                float h = F(p + 0x1F4 + i * 0xD0);
                if (h > top) {
                    joint = F(p + 0x210 + i * 0xD0);
                    top = h;
                }
            }
            float lo = top - F(0x800F46B0u);
            int n = 0;
            if (head > lo)
                n = 1;
            for (int i = 0; i < 4; i++)
                if (F(p + 0x1F4 + i * 0xD0) > lo)
                    n++;
            float base = F(ref + 0x34);
            float tol = F(0x800F46B8u);
            if (top - base > F(0x800F46B4u)) {
                float d = head - base;
                if (d < F(0x800F46BCu)) {
                    if (-d < tol)
                        top = head;
                } else if (d < tol) {
                    top = head;
                }
            }
            target = u2f((uint32_t)n ^ 0x80000000u, 0x800F46C0u) / F(0x800F46B0u) + F(0x800F46BCu);
        }
        float rate = u2f(W(0x800FC960u), 0x800F46C8u);
        float diff = target - scale;
        float down = F(0x800F46B8u) / rate;
        float up = F(0x800F46D0u) / rate;
        if (diff > up)
            F(p + 0x494) = scale + up;
        else if (scale - target > down)
            F(p + 0x494) = scale - down;
        else
            F(p + 0x494) = target;
        F(p + 0x140) = joint;
        F(p + 0x124) = top;
        if (B(W(MGR + 0x518) + 0x5BD) != 6 || top >= F(0x800F46D4u))
            func_80079B5C(p + 0x84, 0x14, F(p + 0x494));
    }
models:
    func_8003D6F8(p + 0xAFFC, W(p + 0x80));
    func_8003CFF8(MGR + 0x2D600, self, W(p + 0x80));
tail:
    if (W(MGR + 0x2D8AC) == 0) {
        uint32_t b = 1 - B(p + 0x498);
        B(p + 0x498) = (uint8_t)b;
        W(p + 0x80) = p + ((b << 6) & 0x3FC0);
    }
}

void func_80043FB0(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    B(p + 0xB392) = 0;
    W(p + 0xB394) = 0;
    for (uint8_t i = 0; i < B(MGR + 0x2D874); i++) {
        uint32_t o = MGR + i * 0xB400u + 0x520;
        if (o == p)
            continue;
        if (W(o + 0xB388) == 0)
            continue;
        if (W(o + 0xB38C) == 0)
            continue;
        if (W(o + 0xB3E0) & 4)
            continue;
        if (W(o + 0x87B8) == p)
            continue;
        if (W(p + 0xB3E0) & 0x2000)
            continue;
        if (B(p + 0xB3C0) != 0 && o == W(p + 0xB3BC))
            continue;
        if (B(o + 0xB3C0) != 0 && p == W(o + 0xB3BC))
            continue;
        W(p + 0xB394 + B(p + 0xB392) * 4) = o;
        B(p + 0xB392) = B(p + 0xB392) + 1;
    }
    for (uint8_t i = 0; i < B(p + 0xB392); i++) {
        for (uint8_t j = 0; j < i; j++) {
            float di = func_8000445C(p + 0xB2F4, W(p + 0xB394 + i * 4) + 0xB2F4);
            float dj = func_8000445C(p + 0xB2F4, W(p + 0xB394 + j * 4) + 0xB2F4);
            if (di < dj) {
                uint32_t t = W(p + 0xB394 + j * 4);
                uint32_t u = W(p + 0xB394 + i * 4);
                W(p + 0xB394 + i * 4) = t;
                W(p + 0xB394 + j * 4) = u;
            }
        }
    }
}

void func_800447FC(uint8_t *self, uint8_t *other) {
    uint32_t p = (uint32_t)self, q = (uint32_t)other;
    int skip = 0;
    if (func_8002C234(W(MGR + 0x2D87C), p + 0xAFCC) != 0)
        skip = 1;
    uint8_t a = B(p + 0x8740);
    if (a == 0x28 || a == 0x36 || a == 0x37 || a == 0x42 || a == 0x43)
        skip = 1;
    if ((H(0x8017D03Cu + B(p + 0x8740) * 0xE) & 0x400) || F(p + 0x8724) > F(0x800F47CCu))
        skip = 1;
    if (skip)
        return;
    float stun = F(0x800F47D0u);
    int idx = 1;
    if (W(p + 0x8738) & 0x100)
        stun = stun - stun / F(0x800F47D4u) * F(0x800F47D8u);
    if (B(p + 0xB36C) == 1 || B(W(q + 0xB3BC) + 0xB380) == B(p + 0xB380)) {
        idx = 0;
        stun = F(0x800F47CCu);
    }
    func_80047590(p + 0x87BC, 0, stun);
    uint32_t tab = (W(p + 0x8738) & 0x100) ? 0x8017E3ECu + idx * 0x1C : 0x8017E3E0u + idx * 0x1C;
    uint32_t bit = W(0x8017E3F8u + idx * 0x1C);
    if (bit == 0xFF)
        bit = 0;
    W(p + 0x8730) |= 1u << bit;
    F(p + 0xB2DC) = F(q + 0xB318) * F(tab);
    F(p + 0xB2E0) = F(tab + 4);
    F(p + 0xB2E4) = F(q + 0xB320) * F(tab + 8);
    func_80046FC4(W(q + 0xB3BC) + 0x87BC);
}
}
