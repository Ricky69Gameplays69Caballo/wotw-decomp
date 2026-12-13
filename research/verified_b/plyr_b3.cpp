// CPlayer methods from PLYR_Main.cpp: SpecialTornadoProcess (0x80042438), the render-volume refresh 0x80042ADC,
// PancakedByExternalForce (0x80043A90), StartConcreteBoots (0x80043CF4), UpdateConcreteBoots (0x80043DE8) and the
// player shutdown 0x80044610.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

struct Vec3 {
    float x, y, z;
};

extern "C" {
void func_80043924(uint8_t *self);
void func_80003A0C(uint32_t mtx, uint32_t rot);
void func_80039848(uint32_t anim, float f, uint32_t unused, uint64_t buttons, Vec3 *v, uint32_t mtx);   // CPlayerAnim::Process
void func_80037E1C(uint32_t anim);
void func_800467AC(uint32_t obj);
void func_80003918(Vec3 *out, uint32_t mtx, Vec3 *in);
void func_80079B08(uint32_t trail, uint32_t src);
void func_800425A4(uint8_t *self);
int func_8003C0AC(uint32_t anim, int a);
void func_800433A4(uint8_t *self);
void func_80047590(uint32_t fx, int a, float f);
void func_80035480(uint32_t anim, int id);
void func_8002EB20(uint32_t camera, int team);
void func_80046D38(uint32_t fx);
void func_80044B7C(uint32_t combat, int a);
void func_8004DFCC(uint32_t obj, int id, int a, int team, int b, int c, int d, float f);
void func_80043E84(uint8_t *self);
void func_80043FB0(uint32_t player);
void func_80048218(uint32_t team);
void func_800466EC(uint32_t obj);
void func_8003BBE0(uint32_t anim);
void func_8002B37C(uint32_t scenery, int obj);

// CPlayer::SpecialTornadoProcess
void func_80042438(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    float k = F(0x800F4684u);
    func_80043924(self);
    func_80003A0C(W(p + 0x80), p + 0xB2E8);
    uint32_t v[3];
    v[0] = W(p + 0xB318);
    v[1] = W(p + 0xB31C);
    v[2] = W(p + 0xB320);
    func_80039848(p + 0x93C, k, 0, 0, (Vec3 *)v, W(p + 0x80));   // r4 is whatever the original left there
    F(W(p + 0x80) + 0x30) = F(p + 0xB2F4);
    F(W(p + 0x80) + 0x34) = F(p + 0xB2F8);
    F(W(p + 0x80) + 0x38) = F(p + 0xB2FC);
    func_80037E1C(p + 0x93C);
    func_800467AC(p + 0x87F0);
    Vec3 pos, out;
    pos.y = F(p + 0xB304);
    pos.z = F(p + 0xB308);
    pos.x = F(p + 0xB300);
    func_80003918(&out, MGR + 0x270, &pos);
    if (out.x < F(0x800F4688u) || out.x > F(0x800F468Cu) || out.y < F(0x800F4690u) || out.y > F(0x800F4694u)) {
        W(p + 0xB3E0) |= 1;                 // outside the arena bounds
    } else {
        W(p + 0xB3E0) &= ~1u;
        func_80079B08(p + 0x8708, p + 0x84);
    }
    func_800425A4(self);
}

void func_80042ADC(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    uint8_t mode = B(MGR + B(p + 0xB380) * 0x38 + 0x2D545);
    if (mode == 1 || mode == 3 || mode == 8)
        return;
    if ((mode == 4 || mode == 9) && W(p + 0xB388) == 0)
        return;
    W(p + 0x610) = 1;
    float x = F(p + 0xB300);
    F(p + 0x4A4) = x;
    float y = F(p + 0xB304);
    F(p + 0x4A8) = y;
    float r = F(0x800F46DCu);
    float h = F(0x800F46D8u);
    float z = F(p + 0xB308);
    F(p + 0x4AC) = z;
    F(p + 0x4B4) = F(p + 0xB300) + F(p + 0x4D4);
    F(p + 0x4B8) = F(p + 0xB304) + F(p + 0x4D8);
    F(p + 0x4C4) = h;
    F(p + 0x4CC) = F(p + 0x4E0);
    F(p + 0x4BC) = F(p + 0xB308) + F(p + 0x4DC);
    W(p + 0x4D0) = 0x100;
    F(p + 0x4C8) = r;
    if (W(p + 0xB3E0) & 0x40) {
        W(p + 0x610) = 0;
    } else {
        F(p + 0x628) = z + r;
        F(p + 0x620) = x + r;
        F(p + 0x624) = y + r;
        F(p + 0x614) = x - r;
        F(p + 0x618) = y - r;
        F(p + 0x61C) = z - r;
    }
    uint16_t saved = H(p + 0x258E);
    H(p + 0x2582) = 1;
    H(p + 0x258E) = 0xFFFF;
    H(p + 0x258E) = saved;
    H(p + 0x2582) = 0;
}

// CPlayer::PancakedByExternalForce
void func_80043A90(uint8_t *self, float f, int full, int anim) {
    uint32_t p = (uint32_t)self;
    if (W(MGR + 0x2D8D0) != 0)
        return;
    if (func_8003C0AC(p + 0x93C, 0) != 0 && full == 0)
        return;
    if (full != 0 && B(p + 0xB36C) == 1)
        func_800433A4(self);
    if (B(p + 0xB36C) != 1)
        func_80047590(p + 0x87BC, 0, f);
    float k = F(0x800F4768u);
    F(p + 0xB2E4) = k;
    F(p + 0xB2DC) = k;
    F(p + 0xB2E0) = k;
    if (full != 0) {
        if (!(W(p + 0xB3E0) & 0x60))
            W(p + 0x8730) |= 0x800000;
    } else {
        W(p + 0x8730) |= 0x4000;
    }
    if (B(p + 0xB383) != 9)
        return;
    if (anim != 0)
        func_80035480(p + 0x93C, 9);
    H(p + 0xB370) = 0;
    func_8002EB20(W(MGR + 0x2D87C), B(p + 0xB382));
    func_80046D38(p + 0x87BC);
}

// CPlayer::StartConcreteBoots
void func_80043CF4(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    if (B(p + 0xB383) == 9) {
        if (W(p + 0x87D8) != 0)
            return;
        if (B(p + 0x8740) == 0x28)
            return;
    }
    uint32_t w = W(p + 0xB3E0);
    if (w & 0x8000)
        return;
    if (w & 0x40000)
        return;
    func_80047590(p + 0x87BC, 0, F(0x800F4778u));
    float t = F(0x800F477Cu);
    W(p + 0xB3E0) |= 0x40000;
    F(p + 0xB378) = t;
    func_80044B7C(p + 0x8770, 0);
    func_80035480(p + 0x93C, 0x4A);
    func_8004DFCC(W(MGR + 0x2D888), 0x21, 0, B(p + 0xB382), 0, 0, 0, F(0x800F4780u));
    H(p + 0xB370) = 0;
    func_8002EB20(W(MGR + 0x2D87C), B(p + 0xB382));
}

// CPlayer::UpdateConcreteBoots
void func_80043DE8(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    if (!(W(p + 0xB3E0) & 0x40000))
        return;
    union {
        uint64_t u;
        double d;
    } fps;
    fps.u = 0x4330000000000000ull | W(0x800FC960u);
    float rate = (float)(fps.d - *(volatile double *)0x800F4788u);
    float t = F(p + 0xB378) - F(0x800F4790u) / rate;
    F(p + 0xB378) = t;
    if (t <= F(0x800F4794u)) {
        func_80043E84(self);
        func_80035480(p + 0x93C, 9);
    }
}

void func_80044610(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    W(p + 0xB388) = 0;
    for (uint8_t i = 0; i < B(MGR + 0x2D874); i++) {
        uint32_t off = i * 0xB400u;
        if (W(MGR + off + 0xB8A8) != 0)
            func_80043FB0(MGR + off + 0x520);
    }
    func_80048218(MGR + B(p + 0xB380) * 0x38 + 0x2D520);
    func_800466EC(p + 0x87F0);
    func_80046D38(p + 0x87BC);
    func_8003BBE0(p + 0x93C);
    func_800433A4(self);
    uint8_t held = B(p + 0xB3F1);
    if (held != 0xC7) {
        func_8002B37C(W(MGR + 0x2D878), held);
        B(p + 0xB3F1) = 0xC7;
    }
    B(p + 0x87AC) = 0x63;
    W(p + 0xB3E0) &= ~0x80000u;
}
}
