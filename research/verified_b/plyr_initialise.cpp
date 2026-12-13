// CPlayer::Initialise (0x8003EB3C): stores team / slot / pad / character / skin / combo settings, looks up the
// player and team name ids from the level setup (+0x571 / +0x574, 0x17 bytes per team), copies the character's
// colour set from 0x8017D468 (0xD8 bytes per character) and tints it towards white by the level's per-player
// shade (+0x564), initialises the anim / combat / AI / collision / trail / shadow sub-objects, picks the voice bank
// and sets the level-dependent render volume (0x800F420C, 12 bytes per level, scaled by 0x800F42DC) and radius
// (0x800F42A8).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_800363E0(uint32_t anim, uint32_t vel, uint32_t pos, uint32_t rot, uint32_t info, int a);
void func_80046030(uint32_t obj, uint32_t info);
void func_800493B8(uint32_t combat, uint32_t info, int a, int b);
void func_8003C3E0(uint32_t col, uint32_t info);
void func_80042C30(uint8_t *self, int team);
void func_8003D2C4(uint32_t shadow, int a, int b);
uint8_t func_8007AA0C(uint32_t audio, int chr);

static inline void tint(uint32_t a, int shade) {
    int v = B(a);
    B(a) = (uint8_t)(v + (100 - v) * shade / 6);
}

void func_8003EB3C(uint8_t *self, uint8_t team, uint8_t slot, uint8_t pad, uint8_t chr, uint8_t skin, uint8_t combo,
                   uint8_t ai, uint8_t level, uint8_t shadow, uint32_t flags) {
    uint32_t p = (uint32_t)self;
    B(p + 0xB384) = skin;
    B(p + 0xB380) = team;
    B(p + 0xB381) = slot;
    B(p + 0xB382) = pad;
    B(p + 0xB383) = chr;
    uint32_t idx = slot + team * 0x17;
    W(p + 0xB2D0) = flags;
    B(p + 0xB385) = B(W(MGR + 0x518) + 0x571 + idx);
    W(p + 0xB3A4) = 0;
    B(p + 0xB386) = B(W(MGR + 0x518) + 0x574 + idx);
    B(p + 0xB3EC) = combo;
    W(p + 0xB37C) = p;
    W(p + 0xB3A0) = 0;
    for (uint8_t i = 0; i <= 3; i++)
        W(p + 0xB3AC + i * 4) = 0;
    B(p + 0xB3C0) = 0;
    W(p + 0xB3E0) &= ~0x800000u;
    W(p + 0xB3BC) = 0;
    uint32_t tab = 0x8017D468u + chr * 0xD8;
    int shade = B(W(MGR + 0x518) + 0x564 + idx);
    W(p + 0xB2D4) = W(tab);
    B(p + 0xB2DA) = B(tab + 6);
    H(p + 0xB2D8) = H(tab + 4);
    tint(p + 0xB2D7, shade);
    tint(p + 0xB2D6, shade);
    tint(p + 0xB2D9, shade);
    tint(p + 0xB2D4, shade);
    tint(p + 0xB2DA, shade);
    tint(p + 0xB2D8, shade);
    if (combo != 0)
        B(p + 0xB2D8) = (uint8_t)(B(p + 0xB2D8) * (uint8_t)((uint32_t)shade / 6));
    func_800363E0(p + 0x93C, p + 0xB2F4, p + 0xB300, p + 0xB2E8, p + 0xB380, shadow);
    func_80046030(p + 0x882C, p + 0xB380);
    func_800493B8(p + 0x62C, p + 0xB380, ai, level);
    func_8003C3E0(p + 0xAFB8, p + 0xB380);
    func_80042C30(self, B(p + 0xB382));
    func_8003D2C4(p + 0xAFFC, pad, shadow);
    B(p + 0xB3F2) = func_8007AA0C(W(MGR + 0x2D894), chr);
    float k = F(0x800F42DCu);
    uint32_t vol = 0x800F420Cu + B(W(MGR + 0x518) + 0x5BD) * 0xC;
    W(p + 0x4D4) = W(vol);
    W(p + 0x4DC) = W(vol + 8);
    W(p + 0x4D8) = W(vol + 4);
    F(p + 0x4D4) = F(p + 0x4D4) * k;
    F(p + 0x4D8) = F(p + 0x4D8) * k;
    F(p + 0x4DC) = F(p + 0x4DC) * k;
    F(p + 0x4E0) = F(0x800F42A8u + B(W(MGR + 0x518) + 0x5BD) * 4);
    W(p + 0xB38C) = 1;
}
}
