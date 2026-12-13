// Small CPlayer methods from PLYR_Main.cpp (0x8003FB4C..0x80044794): sound / effect shutdown, facing tests,
// weapon trail reset, terrain-damage check, external force, ZeroAllVelocities, StoodOnFountain, ApplyForceToPlayer,
// the bounce reaction 0x80043F08, SetMainCameraControlPosition and the player / team name lookups.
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
void func_8007B9F8(uint32_t audio, uint32_t sound);
void func_800368C0(uint32_t anim);
void func_8004715C(uint32_t fx);
void func_800037F8(Vec3 *v);
void func_80079674(uint32_t trail, int a, float f1, float f2, float f3);
int func_8003C0AC(uint32_t anim, int a);
void func_80047590(uint32_t fx, int a, float f);
uint32_t func_8000FFD4(int id);

void func_8003FB4C(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    func_8007B9F8(W(MGR + 0x2D894), p + 0xB35C);
    func_8007B9F8(W(MGR + 0x2D894), p + 0x49C);
    func_800368C0(p + 0x93C);
    func_8004715C(p + 0x87BC);
}

// CPlayer::IsThisPlayerFacingPoint
uint32_t func_800406D0(uint8_t *self, Vec3 *pt, float limit) {
    uint32_t p = (uint32_t)self;
    Vec3 d;
    d.x = pt->x - F(p + 0xB300);
    d.y = pt->y - F(p + 0xB304);
    d.z = pt->z - F(p + 0xB308);
    func_800037F8(&d);
    float dot = F(p + 0xB2F0) * d.z + (F(p + 0xB2E8) * d.x + F(p + 0xB2EC) * d.y);
    if (dot < F(0x800F4350u))
        dot = -dot;
    return dot >= limit;
}

// CPlayer::IsThisPlayerFacingOtherPlayer
uint32_t func_80040784(uint8_t *self) {
    return func_800406D0(self, (Vec3 *)(W((uint32_t)self + 0xB3A0) + 0xB300), F(0x801A5C90u));
}

void func_80042C30(uint8_t *self, int a) {
    uint32_t p = (uint32_t)self;
    func_80079674(p + 0x84, a, F(p + 0xAFD0), F(0x800F46E0u), F(0x800F46E4u));
    uint32_t t = p + 0x154;
    for (int i = 4; i != 0; i--) {
        func_80079674(t, 0, F(p + 0xAFD0), F(0x800F46E0u), F(0x800F46E4u));
        t += 0xD0;
    }
}

// CPlayer::CanPlayerDamageTerrain
uint32_t func_80043174(uint8_t *self) {
    uint8_t a = B((uint32_t)self + 0x8740);
    if ((uint32_t)(a - 0x17) <= 1 || a == 0x2D)
        return 1;
    return 0;
}

// CPlayer::SetExternalForce
void func_80043620(uint8_t *self, Vec3 *v) {
    if (W(MGR + 0x2D8D0) != 0)
        return;
    uint32_t p = (uint32_t)self;
    F(p + 0xB324) = v->x;
    F(p + 0xB328) = v->y;
    F(p + 0xB32C) = v->z;
}

// CPlayer::ZeroAllVelocities
void func_80043924(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    float z = F(0x800F4748u);
    F(p + 0xB32C) = z;
    F(p + 0xB318) = z;
    F(p + 0xB31C) = z;
    F(p + 0xB320) = z;
    F(p + 0xB30C) = z;
    F(p + 0xB310) = z;
    F(p + 0xB314) = z;
    F(p + 0xB2DC) = z;
    F(p + 0xB2E0) = z;
    F(p + 0xB2E4) = z;
    F(p + 0xB324) = z;
    F(p + 0xB328) = z;
}

// CPlayer::StoodOnFountain
void func_80043A08(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    if (func_8003C0AC(p + 0x93C, 0) != 0)
        return;
    if (B(p + 0xB36C) == 1)
        return;
    func_80047590(p + 0x87BC, 0, F(0x800F475Cu));
    W(p + 0x8730) |= 0x10;
    float up = F(0x800F4764u), k = F(0x800F4760u);
    F(p + 0xB2E0) = up;
    F(p + 0xB2E4) = k;
    F(p + 0xB2DC) = k;
}

// CPlayer::ApplyForceToPlayer
void func_80043EE8(uint8_t *self, Vec3 *v) {
    uint32_t p = (uint32_t)self;
    F(p + 0xB2DC) = v->x;
    F(p + 0xB2E0) = v->y;
    F(p + 0xB2E4) = v->z;
}

void func_80043F08(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    if (H(0x8017D03Cu + B(p + 0x8740) * 0xE) & 0x40)
        return;
    if (B(p + 0xB36C) == 1)
        return;
    func_80047590(p + 0x87BC, 0, F(0x800F479Cu));
    W(p + 0x8730) |= 0x800;
}

// CPlayer::SetMainCameraControlPosition
void func_80043F78(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    float k = F(0x800F47A0u);
    F(p + 0xB330) = F(p + 0xB2E8) * k + F(p + 0xB300);
    F(p + 0xB338) = F(p + 0xB2F0) * k + F(p + 0xB308);
    F(p + 0xB334) = F(p + 0xB304);
}

// CPlayer::GetPlayerName
uint32_t func_8004472C(uint8_t *self) {
    uint8_t n = B((uint32_t)self + 0xB385);
    int id;
    if (n == 0)
        id = 0x12;
    else if (n == 1)
        id = 0x13;
    else if (n == 2)
        id = 0xB1;
    else if (n == 3)
        id = 0xB2;
    else
        return 0;
    return func_8000FFD4(id);
}

// CPlayer::GetTeamName
uint32_t func_80044794(uint8_t *self) {
    uint8_t n = B((uint32_t)self + 0xB386);
    int id;
    if (n == 0)
        id = 0xCA;
    else if (n == 1)
        id = 0xCB;
    else if (n == 2)
        id = 0xCC;
    else if (n == 3)
        id = 0xCD;
    else
        return 0;
    return func_8000FFD4(id);
}
}
