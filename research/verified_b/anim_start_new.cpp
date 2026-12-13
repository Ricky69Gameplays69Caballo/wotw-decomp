// CPlayerAnim::StartNewAnim (0x80035480). Switches the player's animation (+0x7E04) to a new one, using the move
// table 0x8017D03C (0xE bytes per animation: +0 flags, +2 sound, +9 base level, +0xC hold time, +0xD blend). It first
// remaps some moves for the robot character (move data +0x84C byte 3 == 9), toggles the combo flag (+0x7DFC 0x200),
// sets the hit-stop speed (+0x7DE8) for guarded / armoured moves and arms the power-up gauge when nobody else is
// powering; then finishes the old animation (stops its sound loops +0x948 / +0x950 / +0x958 / +0x7E14, drops a
// carried object, restores health regeneration rates after a heal, throws sparks); turns a power-up interrupt into a
// knock-down (0x45 / 0x46); computes the move level (+0x928) with the weapon bonus, resets the frame state, plays
// the start sound, sets up the follow-through effects of the new animation, and handles the robot's motor sounds.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define UH(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F0000u + (off))
#define FPS W(0x800FC960u)
#define MOVES 0x8017D03Cu
#define ME W(a + 0x834)
#define SND W(MGR + 0x2D894)
#define CHAR B(W(a + 0x84C) + 3)

extern "C" {
void func_8007B9D4(uint32_t snd, uint32_t loop);
int func_8007B98C(uint32_t snd, uint32_t loop);
int func_8007AA0C(uint32_t snd, int chr);
void func_8007B8AC(void *buf, uint32_t snd, int id, int voice);
void func_8007B90C(void *buf, uint32_t snd, int id, int chr);
void func_8007B844(void *buf, uint32_t snd, int id);
void func_8007B7F4(void *buf, uint32_t snd, int id);
void func_8007C274(uint32_t loop, void *buf);
void func_8007C2F0(void *buf);
void func_80044B7C(uint32_t carry, int a);
void func_80047590(uint32_t health, int a, float rate);
void func_80046768(uint32_t regen, int a);
int func_800492B8(uint32_t spark);
void func_8004DFCC(uint32_t sfx, int id, void *pos, int a, int b, int c, int d, float vol);
uint32_t func_800AF400(uint32_t anims, int id);
int func_800457D0(uint32_t carry, void *out);
void func_80037D40(void *self, float t);
void func_8003CA10(uint32_t blend, int frames);
void func_80036A24(void *self);
void func_80035298(void *self, float t);
void func_80055F90(uint32_t sfx, int who, int a, int b);
void func_80048318(uint32_t slot);
void func_80003604(uint32_t q, int ev, int a, int b);
void func_80043E84(uint32_t player);

static inline void play_loop(uint32_t a, uint32_t loop, int id) {
    uint8_t buf[16];
    int voice = func_8007AA0C(SND, CHAR);
    if (voice == 0xC7)
        return;
    func_8007B8AC(buf, SND, id, voice);
    if (loop)
        func_8007C274(loop, buf);
    func_8007C2F0(buf);
}

static inline void stop_if_playing(uint32_t a, uint32_t loop) {
    if (W(a + 0x7E30) != 0 && func_8007B98C(SND, loop) != 0)
        func_8007B9D4(SND, loop);
}

void StartNewAnim__11CPlayerAnimUc(uint8_t *self, int anim) {
    uint32_t a = (uint32_t)self;
    uint8_t prev_level = B(a + 0x928);
    if (CHAR == 9) {
        uint8_t k = B(a + 0x7E04);
        if (k == 0x28)
            anim = 0x3E;
        else if (k == 0x12 && B(ME + 0x87AD) == 1)
            anim = 0x12;
    }
    uint32_t fl = W(a + 0x7DFC);
    if (fl & 0x20) {
        W(a + 0x7DFC) = fl & ~0x200u;
    } else {
        W(a + 0x7DFC) = fl | 0x200;
        B(a + 0x92B) = 0x6F;
    }
    uint8_t cur = B(a + 0x7E04);
    if ((UH(MOVES + cur * 0xE) & 0x400) || (W(ME + 0xB3E0) & 0x20)) {
        F(a + 0x7DE8) = (uint32_t)(cur - 0x14) <= 1 ? K(0x3EA8) : K(0x3EAC);
        uint32_t me = ME;
        uint8_t c = B(me + 0xB3F4);
        if (c != 0) {
            B(me + 0xB3F4) = c - 1;
            F(a + 0x7DE8) = K(0x3EB0);
        } else {
            uint32_t m = MGR;
            int busy = 0;
            uint8_t n = B(m + 0x2D874);
            for (uint8_t i = 0; i < n; i++) {
                uint32_t pl = m + i * 0xB400 + 0x520;
                if (W(pl + 0xB388) != 0 && H(pl + 0xB3EA) > 0)
                    busy = 1;
            }
            if (!busy && W(MGR + 0x2B0) == 0) {
                if (anim == 9) {
                    uint8_t k = B(a + 0x7E04);
                    if (k == 0x18 || k == 0x1B || k == 0x33 || k == 0x34 || k == 0x3C || k == 0x35)
                        W(ME + 0xB3E0) = W(ME + 0xB3E0) | 0x100000;
                }
                if ((W(a + 0x7DFC) & 0x100000) && (uint32_t)(B(a + 0x7E04) - 0x14) <= 1)
                    W(ME + 0xB3E0) = W(ME + 0xB3E0) | 0x100000;
            }
        }
    }
    switch (B(a + 0x7E04)) {
    case 0x32:
        func_8007B9D4(SND, a + 0x948);
        if (anim == 0x32)
            break;
        func_80044B7C(ME + 0x8770, 0);
        break;
    case 0x36:
        func_80044B7C(ME + 0x8770, 0);
        break;
    case 0x17: {
        uint32_t f = W(a + 0x7DFC);
        if (f & 0x400) {
            func_80047590(ME + 0x87BC, 0, K(0x3EB4));
            W(a + 0x7DFC) = W(a + 0x7DFC) & ~0x400u;
        } else if (f & 0x4000) {
            func_80046768(ME + 0x87F0, 2);
            if (B(W(MGR + 0x518) + 0x5BD) == 9)
                func_80047590(ME + 0x87BC, 0, K(0x3EB8));
            else
                func_80047590(ME + 0x87BC, 0, K(0x3EBC));
            W(a + 0x7DFC) = W(a + 0x7DFC) & ~0x4000u;
        }
        break;
    }
    case 0x3B:
        if (anim != 0x3C && func_800492B8(ME + 0xB054) != 0)
            func_8004DFCC(W(MGR + 0x2D888), 0x36, (void *)(ME + 0xB300), B(W(a + 0x84C) + 2), 0, 0, 0, K(0x3EB0));
        break;
    case 0x2E:
        func_8007B9D4(SND, a + 0x950);
        break;
    case 0x12:
        if (CHAR == 9 && W(ME + 0x87D8) != 0)
            anim = 0x3E;
        break;
    case 0x40:
        if (W(a + 0x7E28) != 0) {
            W(a + 0x7E28) = 0;
            func_8007B9D4(SND, a + 0x7E14);
        }
        break;
    case 6:
        if (CHAR == 9 && W(a + 0x7E24) == 0) {
            W(a + 0x7E24) = 1;
            play_loop(a, a + 0x7E0C, 0xD);
        } else {
            stop_if_playing(a, a + 0x958);
        }
        break;
    case 0x3A:
        stop_if_playing(a, a + 0x958);
        break;
    }
    if (W(ME + 0xB3E0) & 0x8000) {
        if (anim == 0x18) {
            anim = 0x46;
            func_80044B7C(ME + 0x8770, 0);
        } else if (!((anim >= 0x14 && anim <= 0x17) || (anim >= 0x19 && anim <= 0x1B) || anim == 0x2E || anim == 0x30 ||
                     anim == 0x32 || anim == 0x35 || anim == 0x3B || anim == 0x3D)) {
            anim = 0x45;
            func_80044B7C(ME + 0x8770, 0);
        }
    }
    uint8_t bonus = B(ME + 0x87AD);
    if (CHAR == 9 && anim != 0x12)
        bonus = 0;
    uint32_t e = MOVES + anim * 0xE;
    if (bonus == 1) {
        uint16_t f = UH(e);
        if (!(f & 4) || !(f & 2))
            bonus = 0;
    } else if (bonus == 2) {
        uint16_t f = UH(e);
        if (!(f & 8)) {
            bonus = 0;
        } else {
            if (!(f & 2))
                bonus = 1;
            if (!(f & 4))
                bonus = bonus - 1;
        }
    }
    float zero = K(0x3EB0);
    UH(a + 0x1C42) = 1;
    B(a + 0x1C48) = 0xFF;
    UH(a + 0x1C40) = 0;
    F(a + 0x7DEC) = zero;
    F(a + 0x1C3C) = zero;
    B(a + 0x7E04) = anim;
    uint32_t f2 = W(a + 0x7DFC) & 0xFFFF4752u;
    uint8_t level = B(e + 9) + bonus;
    B(a + 0x928) = level;
    uint8_t set = B(a + 0x8C8 + level);
    W(a + 0x7DFC) = f2 & ~0x80000u;
    B(a + 0x927) = set;
    UH(a + 0x1C44) = set;
    if ((uint32_t)(anim - 0x14) > 1)
        W(a + 0x7DFC) = f2 & ~0x180000u;
    if (B(a + 0x7E04) != 0xE)
        W(a + 0x7DFC) = W(a + 0x7DFC) & ~0x10000u;
    if (B(a + 0x928) != prev_level && (UH(e) & 0x10)) {
        F(a + 0x8C4) = zero;
        W(a + 0x7DFC) = W(a + 0x7DFC) | 1;
        uint8_t hold = B(e + 0xC);
        B(a + 0x92A) = hold;
        if (FPS > 0x1E)
            B(a + 0x92A) = hold << 1;
    }
    uint32_t frames = func_800AF400(a + 0x1C94, B(a + 0x927));
    W(a + 0x938) = 1;
    UH(a + 0x934) = frames - 1;
    UH(a + 0x7DFA) = frames;
    int held = 0;
    uint8_t tmp[8];
    if (anim == 0x12) {
        uint32_t o = W(W(a + 0x848));
        if (o != 0) {
            if (B(o + 0xB36C) == 0) {
                held = 1;
            } else if (func_800457D0(ME + 0x8770, tmp) != 0) {
                uint32_t q = W(ME + 0xB3A0);
                if (q != 0 && B(W(a + 0x84C)) == B(q + 0xB380))
                    held = 1;
            }
        }
    } else {
        if (func_800457D0(ME + 0x8770, tmp) != 0 || B(ME + 0x87AF) == 7)
            held = 1;
    }
    if ((UH(e) & 0x80) && held == 0)
        func_80037D40(self, K(0x3EB0));
    F(ME + 0xB31C) = K(0x3EB0);
    func_8003CA10(a + 0x850, B(e + 0xD));
    func_80036A24(self);
    B(ME + 0xB3F0) = 0;
    uint16_t s = UH(MOVES + B(a + 0x7E04) * 0xE + 2);
    uint8_t buf[16];
    if (s != 0x3E5) {
        if (s & 0x8000)
            func_8007B844(buf, SND, s & 0x7FFF);
        else
            func_8007B90C(buf, SND, s, CHAR);
        func_8007C2F0(buf);
    }
    switch (B(a + 0x7E04)) {
    case 0: case 1: case 3: case 4:
        func_80035298(self, K(0x3EC0));
        if (H(a + 0x7E02) == 0)
            UH(a + 0x7E00) = UH(a + 0x7E00) | 0x400;
        break;
    case 0x1E: case 0x1F: case 0x21: case 0x22: case 0x24: case 0x25:
        func_80035298(self, K(0x3EC4));
        if (H(a + 0x7E02) == 0)
            UH(a + 0x7E00) = UH(a + 0x7E00) | 0x400;
        break;
    case 2: case 5:
        func_80035298(self, K(0x3EC0));
        break;
    case 0x20: case 0x23: case 0x26: case 0x27:
        func_80035298(self, K(0x3EC4));
        break;
    case 0x17:
        F(ME + 0xB3C8) = K(0x3EC8);
        break;
    case 0xF:
        func_80055F90(W(MGR + 0x2D888), B(W(a + 0x84C) + 2), 3, 1);
        break;
    case 0xA: {
        uint32_t me = ME;
        float pos[3];
        volatile uint32_t *P = (volatile uint32_t *)pos;
        P[0] = W(me + 0xAFD4);
        P[2] = W(me + 0xAFDC);
        P[1] = W(me + 0xAFD8);
        float r = F(me + 0xAFD0);
        volatile float *PF = pos;
        PF[1] = PF[1] - (r + r) / K(0x3ECC);
        func_8004DFCC(W(MGR + 0x2D888), 0x25, pos, 0, 0, 0, 0, K(0x3EB0));
        break;
    }
    case 0x37:
        if (!(W(a + 0x7DFC) & 0x10) && W(MGR + 0x2D8D4) == 0)
            func_80048318(MGR + B(W(a + 0x84C)) * 0x38 + 0x2D520);
        break;
    case 0x36:
        func_80003604(W(MGR + 0x2D884), 0x403, B(W(a + 0x84C)), B(W(a + 0x84C) + 1));
        break;
    case 0x43: {
        uint32_t i = B(W(a + 0x84C)) * 0x38;
        if (W(MGR + 0x2D54C + i) != 0) {
            W(MGR + 0x2D54C + i) = 0;
        } else {
            func_80048318(MGR + i + 0x2D520);
            uint32_t x = W(MGR + 0x2D534 + B(W(a + 0x84C)) * 0x38);
            UH(x + 0x920) = FPS * 0x14;
        }
        break;
    }
    case 0x42:
        func_80044B7C(ME + 0x8770, 0);
        W(0x8017F108u) = 0;
        break;
    case 0x32:
        func_8007B90C(buf, SND, 6, CHAR);
        func_8007C274(a + 0x948, buf);
        func_8007C2F0(buf);
        UH(a + 0x944) = 8;
        break;
    case 0x34:
    case 0x3C:
        func_8007B90C(buf, SND, 7, CHAR);
        func_8007C2F0(buf);
        break;
    case 0x2E:
        func_8007B844(buf, SND, 4);
        func_8007C274(a + 0x950, buf);
        func_8007C2F0(buf);
        break;
    case 0x40:
        if (W(a + 0x7E28) == 0) {
            W(a + 0x7E28) = 1;
            play_loop(a, a + 0x7E14, 7);
        }
        break;
    case 0x41:
        play_loop(a, 0, 6);
        break;
    case 0x49:
        func_8007B7F4(buf, SND, B(0x8017D468u + CHAR * 0xD8 + 0xD2) == 0 ? 0xA : 9);
        func_8007C2F0(buf);
        break;
    case 0x45:
        func_80043E84(ME);
        break;
    }
    if (CHAR == 9) {
        if ((uint32_t)(B(a + 0x7E04) - 7) <= 1) {
            if (W(a + 0x7E2C) == 0) {
                W(a + 0x7E2C) = 1;
                play_loop(a, a + 0x7E1C, 0x15);
            }
        } else if (W(a + 0x7E2C) != 0) {
            W(a + 0x7E2C) = 0;
            func_8007B9D4(SND, a + 0x7E1C);
        }
        if (B(a + 0x7E04) == 0x2B && W(a + 0x7E24) != 0) {
            W(a + 0x7E24) = 0;
            func_8007B9D4(SND, a + 0x7E0C);
        }
    }
}
}
