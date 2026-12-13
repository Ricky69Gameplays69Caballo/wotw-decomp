// Front-end character portrait control (0x80011E6C init, 0x80011F2C render). The control keeps the team index at
// +0x738, the team's character at +0x739, the selected frame at +0x73A, five portrait sprites (+0x74 + i * 0x2C)
// sharing the colour at +0x714, a frame label at +0x150 and a bobbing animation (scale +0x728, label scale +0x72C,
// speed +0x730, frame counter +0x734, enabled by +0x724; +0x73C forces the selected look).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_800101B8(uint8_t *sprite, uint32_t gds);                     // C2DSprite::setGDS
void func_80011284(uint8_t *label, float sx, float sy);
void func_80011094(uint8_t *label);
int func_8001210C(uint8_t *self, int character);
void func_800100CC(uint8_t *sprite, const char *shader);               // C2DSprite::setCurrentShader
void func_8001034C(uint8_t *sprite, float sx, float sy);               // sprite scale
void func_80010108(uint8_t *sprite);                                   // draw sprite
}

typedef void (*VFn)(uint32_t self);

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" void func_80011E6C(uint8_t *self, int team) {
    B(self + 0x738) = team;
    W(self + 0x44) = 0;
    B(self + 0x739) = B(W(MGR + 0x518) + 0x56B + team * 0x17);
    W(self + 0x71C) = 0x80;
    W(self + 0x720) = 0x7F;
    W(self + 0x714) = 0x80;
    W(self + 0x718) = 0x80;
    for (uint8_t i = 0; i != 5; i++) {
        uint32_t off = i * 0x2C;
        W(self + 0x9C + off) = (uint32_t)(self + 0x714);
        func_800101B8(self + off + 0x74, W(MGR + 0x518) + 0x468);
    }
    uint32_t vt = W(self + 0x70);
    ((VFn)W(vt + 0x24))((uint32_t)self + SH(vt + 0x20));
}

extern "C" void func_80011F2C(uint8_t *self) {
    if (W(self + 0x44) == 0)
        return;
    if (B(0x8017371Au + B(self + 0x739) * 6) == 1 && W(self + 0x73C) == 0)
        return;
    if (W(self + 0x724) != 0) {
        float speed = F(self + 0x730);
        float scale = F(self + 0x728) + speed;
        float label = fmadds(speed, F(0x800F1448u), F(self + 0x72C));
        F(self + 0x728) = scale;
        F(self + 0x72C) = label;
        int n = W(self + 0x734) + 1;
        W(self + 0x734) = n;
        if (n > 0x14) {
            W(self + 0x734) = 0;
            F(self + 0x730) = -speed;
        }
    } else {
        F(self + 0x728) = F(0x800F144Cu);
        F(self + 0x72C) = F(0x800F1448u);
        W(self + 0x734) = 0;
    }
    if (W(self + 0x73C) != 0)
        F(self + 0x72C) = F(0x800F1450u);
    func_80011284(self + 0x150, F(self + 0x72C), F(self + 0x72C));
    F(self + 0x18C) = F(self + 0x3C);
    F(self + 0x190) = F(self + 0x40);
    if (W(self + 0x73C) == 0 || W(self + 0x4C) != 0)
        func_80011094(self + 0x150);
    F(self + 0x94 + B(self + 0x73A) * 0x2C) = F(self + 0x3C);
    F(self + 0x98 + B(self + 0x73A) * 0x2C) = F(self + 0x40);
    int look = func_8001210C(self, B(0x801A5B48u + B(self + 0x73A) + B(self + 0x739) * 6));
    func_800100CC(self + B(self + 0x73A) * 0x2C + 0x74, (const char *)(0x801736E8u + look * 5));
    func_8001034C(self + B(self + 0x73A) * 0x2C + 0x74, F(self + 0x728), F(self + 0x728));
    func_80010108(self + B(self + 0x73A) * 0x2C + 0x74);
}
