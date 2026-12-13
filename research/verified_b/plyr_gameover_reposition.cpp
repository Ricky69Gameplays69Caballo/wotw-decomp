// CPlayer::GameOverRepositionCharacter (0x800407BC): picks the end-of-game spot -- a spawn point from the manager
// table +0x4BC (by mode flag / team / pad) in small games, otherwise a place on the level's podium line
// (0x800F4354, 0x30 bytes per level) spaced by slot number or by the number of earlier winners -- then copies it to
// the position, lifts it by the collision radius, faces the spawn direction, re-aims the camera and zeroes all motion.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define D(a) (*(volatile double *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_80043F78(uint8_t *self);

static inline float u2f(uint32_t v) {
    union {
        uint64_t u;
        double d;
    } c;
    c.u = 0x4330000000000000ull | v;
    return (float)(c.d - D(0x800F45C8u));
}

static inline void copy3(uint32_t dst, uint32_t src) {
    W(dst) = W(src);
    W(dst + 8) = W(src + 8);
    W(dst + 4) = W(src + 4);
}

void func_800407BC(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    uint32_t m = MGR;
    W(p + 0x8730) |= 0x40000;
    uint32_t n = B(m + 0x2D874);
    int idx = 0;
    if (n <= 2 || B(W(m + 0x518) + 0x5BF) == 2) {
        uint32_t w = W(p + 0xB3E0);
        if (w & 0x100)
            idx = 2;
        else if (w & 0x200)
            idx = 3;
        else if (w & 0x400)
            idx = B(p + 0xB380) != 0 ? 9 : 8;
        copy3(p + 0xB2F4, W(MGR + 0x4BC + idx * 4));
    } else {
        uint32_t w = W(p + 0xB3E0);
        uint32_t t = 0x800F4354u + B(W(m + 0x518) + 0x5BD) * 0x30;
        if (w & 0x100) {
            float s = u2f(B(p + 0xB381));
            copy3(p + 0xB2F4, t);
            float dx = (F(t + 0xC) - F(t)) * s;
            float dy = (F(t + 0x10) - F(t + 4)) * s;
            float dz = (F(t + 0x14) - F(t + 8)) * s;
            idx = 8;
            F(p + 0xB2F4) = F(p + 0xB2F4) + dx;
            F(p + 0xB2F8) = F(p + 0xB2F8) + dy;
            F(p + 0xB2FC) = F(p + 0xB2FC) + dz;
        } else if (w & 0x200) {
            uint32_t cnt = 0;
            idx = 0xA;
            if (cnt < n && m + 0x520 != p) {
                uint8_t i = 0;
                for (;;) {
                    if (W(m + i * 0xB400u + 0xB900) & 0x200)
                        cnt = (uint8_t)(cnt + 1);
                    i++;
                    if (i >= n)
                        break;
                    if (m + i * 0xB400u + 0x520 == p)
                        break;
                }
            }
            float s = u2f(cnt);
            float dx = (F(t + 0x18) - F(t + 0x24)) * s;
            float dy = (F(t + 0x1C) - F(t + 0x28)) * s;
            float dz = (F(t + 0x20) - F(t + 0x2C)) * s;
            copy3(p + 0xB2F4, t + 0x24);
            F(p + 0xB2F4) = F(p + 0xB2F4) + dx;
            F(p + 0xB2F8) = F(p + 0xB2F8) + dy;
            F(p + 0xB2FC) = F(p + 0xB2FC) + dz;
        } else if (w & 0x400) {
            uint8_t pad = B(p + 0xB382);
            if (pad == 0)
                idx = 8;
            else if (pad == 1)
                idx = 9;
            else if (pad == 2)
                idx = 0xA;
            else
                idx = 0xB;
            copy3(p + 0xB2F4, W(MGR + 0x4BC + idx * 4));
        }
    }
    copy3(p + 0xB300, p + 0xB2F4);
    F(p + 0xB304) = F(p + 0xB304) + F(p + 0xAFD0);
    copy3(p + 0xB2E8, W(MGR + 0x4BC + idx * 4) + 0xC);
    func_80043F78(self);
    float z = F(0x800F45D0u);
    B(p + 0x8742) = 0;
    F(p + 0xB2E4) = z;
    F(p + 0xB318) = z;
    F(p + 0xB31C) = z;
    F(p + 0xB320) = z;
    F(p + 0xB30C) = z;
    F(p + 0xB310) = z;
    F(p + 0xB314) = z;
    F(p + 0xB2DC) = z;
    F(p + 0xB2E0) = z;
}
}
