// Mid-size CPlayer methods from PLYR_Main.cpp: GetPlayerWeaponAttack (0x80043088), ClearPowerup (0x800433A4),
// TornadoHasControl (0x80043658), TornadoUpdate (0x8004378C), AttackedByBees (0x80043964), HeldBombExplodes
// (0x80043BD0), StandOnMine (0x80043C64) and StopConcreteBoots (0x80043E84).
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
int func_800457A4(uint32_t combat);
void func_8003E8E0(uint32_t obj, int a, int b);
void func_8003E8D4(uint32_t obj);
void func_8007B9D4(uint32_t audio, uint32_t sound);
void func_80044B7C(uint32_t combat, int a);
void func_80046D38(uint32_t fx);
void func_80035480(uint32_t anim, int id);
void func_8002B37C(uint32_t scenery, int obj);
void func_8007B90C(uint8_t *snd, uint32_t audio, int id, int chr);
void func_8007C274(uint32_t sound, uint8_t *snd);
void func_8007C2F0(uint8_t *snd);
void func_8002EB20(uint32_t camera, int team);
void func_80043814(uint8_t *self, Vec3 *v, float f);
void func_80004398(uint32_t rot, float f);
int func_8003C0AC(uint32_t anim, int a);
void func_80047590(uint32_t fx, int a, float f);
void func_80037D78(uint32_t anim, Vec3 *v, float f);
void func_8007B7F4(uint8_t *snd, uint32_t audio, int id);

// CPlayer::GetPlayerWeaponAttack
uint32_t func_80043088(uint8_t *self, Vec3 *out, float *radius) {
    uint32_t p = (uint32_t)self;
    uint8_t atk = B(0x8017D03Cu + B(p + 0x8740) * 0xE + 0xB);
    if (atk == 0)
        return 0;
    uint32_t idx = atk + B(p + 0xB383) * 0x13;
    uint32_t frame = H(p + 0x257C);
    uint8_t lo = B(0x8017CDC8u + idx);
    uint8_t hi = B(0x8017CE99u + idx);
    if (frame <= lo)
        return 0;
    if (frame >= hi)
        return 0;
    if (func_800457A4(p + 0x8770) == 0)
        return 0;
    out->x = F(p + 0x869C + B(p + 0x8741) * 0xC);
    out->y = F(p + 0x86A0 + B(p + 0x8741) * 0xC);
    out->z = F(p + 0x86A4 + B(p + 0x8741) * 0xC);
    *radius = F(0x800F4700u);
    return 1;
}

// CPlayer::ClearPowerup
void func_800433A4(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    uint8_t s = B(p + 0xB36C);
    if (s != 1) {
        if (s != 2)
            goto done;
        func_8003E8E0(p + 0x8800, 0, 4);
        func_8003E8D4(p + 0x8800);
    }
    func_8007B9D4(W(MGR + 0x2D894), p + 0xB35C);
done:
    B(p + 0xB36C) = 0x63;
    F(p + 0xB364) = F(0x800F4720u);
}

// CPlayer::TornadoHasControl
void func_80043658(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    if (W(MGR + 0x2D8D0) != 0)
        return;
    W(p + 0xB3E0) |= 0x2000;
    func_80044B7C(p + 0x8770, 0);
    func_80046D38(p + 0x87BC);
    func_80035480(p + 0x93C, 0x2D);
    uint8_t held = B(p + 0xB3F1);
    if (held != 0xC7) {
        func_8002B37C(W(MGR + 0x2D878), held);
        B(p + 0xB3F1) = 0xC7;
    }
    uint8_t snd[8];
    uint32_t m = MGR;
    if (B(W(m + 0x518) + 0x5BD) == 0xC) {
        func_8007B90C(snd, W(m + 0x2D894), 0xA, B(p + 0xB383));
        func_8007C274(p + 0x49C, snd);
        func_8007C2F0(snd);
    } else {
        func_8007B90C(snd, W(m + 0x2D894), 2, B(p + 0xB383));
        func_8007C274(p + 0x49C, snd);
        func_8007C2F0(snd);
    }
    H(p + 0xB370) = 0;
    func_8002EB20(W(MGR + 0x2D87C), B(p + 0xB382));
}

// CPlayer::TornadoUpdate
void func_8004378C(uint8_t *self, Vec3 *v, float f) {
    if (W(MGR + 0x2D8D0) != 0)
        func_80043814(self, v, f);
    uint32_t p = (uint32_t)self;
    if (W(p + 0xB3E0) & 0x2000) {
        func_80004398(p + 0xB2E8, f);
        F(p + 0xB2F4) = v->x;
        F(p + 0xB2F8) = v->y;
        F(p + 0xB2FC) = v->z;
    }
}

// CPlayer::AttackedByBees
void func_80043964(uint8_t *self, Vec3 *v) {
    uint32_t p = (uint32_t)self;
    if (func_8003C0AC(p + 0x93C, 0) != 0)
        return;
    if (B(p + 0xB36C) == 1)
        return;
    func_80047590(p + 0x87BC, 0, F(0x800F474Cu));
    float k = F(0x800F4750u), up = F(0x800F4754u);
    W(p + 0x8730) |= 0x10;
    F(p + 0xB2E0) = up;
    F(p + 0xB2E4) = k;
    F(p + 0xB2DC) = k;
    func_80037D78(p + 0x93C, v, F(0x800F4758u));
}

// CPlayer::HeldBombExplodes
void func_80043BD0(uint8_t *self, float f) {
    uint32_t p = (uint32_t)self;
    if (func_8003C0AC(p + 0x93C, 0) != 0)
        return;
    func_80044B7C(p + 0x8770, 0);
    if (B(p + 0xB36C) != 1)
        func_80047590(p + 0x87BC, 0, f);
    float k = F(0x800F476Cu);
    W(p + 0x8730) |= 0x80000;
    F(p + 0xB2E4) = k;
    F(p + 0xB2DC) = k;
    F(p + 0xB2E0) = k;
}

// CPlayer::StandOnMine
void func_80043C64(uint8_t *self, float f) {
    uint32_t p = (uint32_t)self;
    if (func_8003C0AC(p + 0x93C, 0) != 0)
        return;
    if (B(p + 0xB36C) == 1)
        return;
    func_80047590(p + 0x87BC, 0, f);
    float k = F(0x800F4770u), up = F(0x800F4774u);
    W(p + 0x8730) |= 0x10;
    F(p + 0xB2E0) = up;
    F(p + 0xB2E4) = k;
    F(p + 0xB2DC) = k;
}

// CPlayer::StopConcreteBoots
void func_80043E84(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    uint32_t w = W(p + 0xB3E0);
    if (!(w & 0x40000))
        return;
    uint8_t snd[8];
    W(p + 0xB3E0) = w & ~0x40000u;
    F(p + 0xB378) = F(0x800F4798u);
    func_8007B7F4(snd, W(MGR + 0x2D894), 6);
    func_8007C2F0(snd);
}
}
