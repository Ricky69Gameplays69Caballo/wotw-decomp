// CPlayer::HitByFlyingObect (0x80042CB0): the team-2 special case (flags 0x8017F108), combo bookkeeping between the
// victim and the thrower (+0x62C combo objects, +0xB3EC combo flags), immunity checks, then the knock-back strength
// from the level / object-kind table 0x8017DDC6 and the reaction table 0x8017E3E0 (0x1C bytes per entry).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_8004DF84(uint32_t combo, uint32_t other);
void func_8004DFB0(uint32_t combo, uint8_t *other);
void func_8004DB2C(uint32_t combo);
void func_80046FC4(uint32_t fx, float f);
int func_8002C234(uint32_t camera, uint32_t pos);
void func_80047590(uint32_t fx, int a, float f);

void func_80042CB0(uint8_t *self, uint8_t *obj, uint8_t thrower) {
    uint32_t p = (uint32_t)self, ob = (uint32_t)obj;
    if (B(W(MGR + 0x518) + 0x5BF) == 2) {
        uint8_t team = B(p + 0xB380);
        if (team == 1 && B(W(ob + 0x1B94) + 0x85) == 2) {
            W(0x8017F108u) = team;
            return;
        }
    }
    if (B(ob + 0x1BAA) != 0x63) {
        uint32_t o = MGR + B(ob + 0x1BA5) * 0xB400u + 0x520;
        if (B(p + 0xB3EC) != 0)
            func_8004DF84(p + 0x62C, o);
        if (B(o + 0xB3EC) != 0) {
            func_8004DFB0(o + 0x62C, self);
            if (B(o + 0xB3EC) != 0)
                func_8004DB2C(o + 0x62C);
        }
        func_80046FC4(o + 0x87BC, F(0x800F46E8u));
    }
    int skip = 0;
    if (func_8002C234(W(MGR + 0x2D87C), p + 0xAFCC) != 0)
        skip = 1;
    uint8_t a = B(p + 0x8740);
    if (a == 0x28 || a == 0x36 || a == 0x37 || a == 0x42 || a == 0x43)
        skip = 1;
    if (B(p + 0xB383) == 9) {
        a = B(p + 0x8740);
        if (a == 0x12 || a == 0x40 || a == 0x3E)
            skip = 1;
    }
    if (B(ob + 0x1BA7) != 3) {
        if ((H(0x8017D03Cu + B(p + 0x8740) * 0xE) & 0x400) || F(p + 0x8724) > F(0x800F46ECu))
            skip = 1;
    }
    if (skip)
        return;
    B(p + 0xB3EF) = thrower;
    int heavy = 0, crush = 0, kind = 0;
    int shield = (W(p + 0x8738) >> 8) & 1;
    switch (B(ob + 0x1BA9)) {
    case 0:
        kind = 0;
        break;
    case 1:
        heavy = 1;
        kind = 3;
        break;
    case 2:
        crush = 1;
        kind = 4;
        break;
    case 3:
        kind = 5;
        break;
    }
    uint32_t idx = B(0x8017DDC6u + kind + B(W(ob + 0x1B94) + 0x85) * 6 + B(W(MGR + 0x518) + 0x5BD) * 0x78);
    float stun;
    if (W(p + 0x87D8) != 0) {
        stun = F(0x800F46ECu);
        idx = 0;
    } else {
        stun = F(0x800F46F0u);
        if (shield != 0 && crush == 0)
            stun = stun - stun / F(0x800F46F4u) * F(0x800F46F8u);
        if (kind == 3)
            stun = stun * F(0x800F46FCu);
        else if (kind == 4)
            stun = stun + stun;
    }
    if (B(p + 0xB36C) == 1) {
        idx = 0;
        stun = F(0x800F46ECu);
    }
    uint32_t tab;
    if (shield != 0 && crush == 0) {
        if (heavy != 0) {
            W(p + 0x8730) |= 1u << W(0x8017E3E0u + 0x34);
            tab = 0x8017E3E0u + 0x1C;
        } else {
            tab = 0x8017E3ECu + idx * 0x1C;
        }
        func_80047590(p + 0x87BC, 0, stun);
    } else {
        func_80047590(p + 0x87BC, 0, stun);
        uint32_t bit = W(0x8017E3F8u + idx * 0x1C);
        if (bit == 0xFF)
            bit = 0;
        W(p + 0x8730) |= 1u << bit;
        tab = 0x8017E3E0u + idx * 0x1C;
    }
    F(p + 0xB2DC) = F(ob + 0x1B60) * F(tab);
    F(p + 0xB2E0) = F(tab + 4);
    W(p + 0x8738) |= 0x100000;
    F(p + 0xB2E4) = F(ob + 0x1B68) * F(tab + 8);
}
}
