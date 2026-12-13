// Beach special event logic: stop (0x80067E00), wave volume test (0x80067E98) and pickup test (0x80068050).
// The wave test reports whether an object (position +8, height +4) plus an offset lies inside the wave box, whose
// far edge grows with the wave timer +0x3F28 in state 2, and is below the wave surface found by func_80079B08.
// The pickup test lets an object collect one of the two pickups (+0x3264 + k * 0xBFC, state +0x3280: 1 waiting,
// 2 taken, 3 gone) when within its radius plus a margin, playing the pickup sound.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F5000u + (off))
#define NONE 0xC7

extern "C" {
void func_8002B37C(uint32_t camera, int effect);
void func_80079B08(float *point, void *result);                        // surface query
void func_8004DFCC(uint32_t sfx, int id, int a, int player, int b, int c, int d, float volume);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" void func_80067E00(uint8_t *self) {
    B(self + 0x4668) = 0;
    B(self + 0x3E7C) = 0;
    W(self + 0x45E4) = 1;
    W(self + 0x3F28) = 0;
    B(self + 0x3280) = 0;
    for (int k = 0; k < 2; k++) {
        uint8_t effect = B(self + 0x45E0 + k);
        if (effect != NONE) {
            func_8002B37C(W(MGR + 0x2D878), effect);
            B(self + 0x45E0 + k) = NONE;
        }
    }
}

extern "C" int func_80067E98(uint8_t *self, uint8_t *obj, float *offset) {
    struct {                    // mirrors sp+8 .. sp+0x110
        float p[3];
        float pad;
        float q[3];
        float pad2;
        uint8_t result[0xE8];
    } f;
    uint8_t state = B(self + 0x4668);
    float surface = F(self + 0x4664) + K(0xB50);
    int inside = 0, hit = 0;
    if (state > 1) {
        f.p[0] = F(obj + 8) + offset[0];
        f.p[1] = F(obj + 0xC) + offset[1];
        f.p[2] = F(obj + 0x10) + offset[2];
        float far = K(0xB54);
        if (state == 2) {
            uint32_t t = W(self + 0x3F28);
            if (t > 0x2D && t <= 0x45)
                far = (((float)t - K(0xB60)) * K(0xB64)) / K(0xB68) + K(0xB6C);
            else if (B(self + 0x4668) == 2 && t <= 0x2D)
                far = K(0xB70);
        }
        float x = f.p[0];
        if (x >= K(0xB6C) && x <= far && f.p[1] <= surface && f.p[2] >= K(0xB74) && f.p[2] <= K(0xB78))
            inside = 1;
        if (inside) {
            f.q[0] = x;
            f.q[2] = f.p[2];
            f.q[1] = surface;
            func_80079B08(f.q, f.result);
            if (*(volatile float *)(f.result + 0xBC) > F(obj + 4))
                hit = 1;
        }
    }
    return hit;
}

extern "C" int func_80068050(uint8_t *self, uint8_t *obj) {
    float margin = K(0xB7C);
    for (uint8_t k = 0; k != 2; k++) {
        uint8_t *mine = self + k * 0xBFC;
        if (B(mine + 0x3280) != 1)
            continue;
        uint8_t *other = self + (1 - k) * 0xBFC;
        if (B(other + 0x3280) == 2)
            continue;
        volatile float d[3];
        float dy = F(obj + 0xC) - F(mine + 0x3284);
        float dx = F(obj + 8) - F(mine + 0x3264);
        float dz = F(obj + 0x10) - F(mine + 0x326C);
        float d2 = fmadds(dz, dz, fmadds(dx, dx, dy * dy));
        d[0] = dx;
        d[1] = dy;
        d[2] = dz;
        float r = F(obj + 4) + margin;
        if (d2 < r * r) {
            func_8004DFCC(W(MGR + 0x2D888), 0x1D, 0, (uint8_t)(B(obj) - 1), 0, 1, 0, K(0xB80));
            B(mine + 0x3280) = 2;
            F(mine + 0x3264) = F(obj + 8);
            F(mine + 0x326C) = F(obj + 0x10);
            if (B(other + 0x3280) == 1)
                B(other + 0x3280) = 3;
            return 1;
        }
    }
    return 0;
}
