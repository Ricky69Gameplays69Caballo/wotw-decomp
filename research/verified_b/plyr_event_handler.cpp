// PLYR_EventHandler (0x8003FBB4), the player message handler registered by the boot code:
//   0x106 time up   -- average each team's score (+0x87E0) to find the leader (0x42 = tie / none), mark the
//                      showcase player, show the "time up" banner and freeze everybody (+0xB3E0 |= 0x80);
//   0x104 round end -- stop every player's anims / attacks, then flag winners (0x100) and losers (0x200) by team,
//                      or everybody as a draw (0x400);
//   0x105 round start -- reset each player's effects, powerups and boots, reposition them, give back held objects,
//                      stagger the intro timers (+0xB3E4) by result group, announce the winner, and start the
//                      round timer, camera passes and music.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define D(a) (*(volatile double *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FPS W(0x800FC960u)
#define NOINTRO W(0x801A5C94u)
#define SLOT(m, i) ((m) + (uint32_t)(i) * 0xB400u + 0x520)

extern "C" {
int func_8000C6E4(void);
void func_80003604(uint32_t q, int ev, int a, int b);
void func_800607F4(uint32_t hud);
uint32_t func_8000FFD4(int id);
void func_8005FB44(uint32_t hud, uint32_t a, uint32_t b, int c, int d, float x, float y);
void func_80044B7C(uint32_t combat, int a);
void func_8007B878(uint8_t *snd, uint32_t audio, int id);
void func_8007B90C(uint8_t *snd, uint32_t audio, int id, int chr);
void func_8007B7F4(uint8_t *snd, uint32_t audio, int id);
void func_8007C2F0(uint8_t *snd);
void func_80046B44(void);
void func_8002E96C(uint32_t camera);
void func_8003BBE0(uint32_t anim);
void func_80035480(uint32_t anim, int id);
void func_8002C118(uint32_t scenery);
void func_800492B8(uint32_t obj);
void func_8003E8D4(uint32_t fx);
void func_8003E8E0(uint32_t fx, int a, int b);
void func_800466EC(uint32_t obj);
void func_800433A4(uint32_t player);
void func_80046D38(uint32_t fx);
void func_800407BC(uint32_t player);
uint8_t func_8002B2E8(uint32_t scenery, uint32_t pos, uint32_t dir, int a, int b);
void func_8002B37C(uint32_t scenery, int obj);
uint32_t func_8004472C(uint32_t player);
uint32_t func_80044794(uint32_t player);
void func_80048218(uint32_t team);
void func_8002EBCC(uint32_t camera, int pass);
void func_8002BE8C(uint32_t scenery, float f);

static inline float s2f(uint32_t v) {
    union {
        uint64_t u;
        double d;
    } c;
    c.u = 0x4330000000000000ull | (v ^ 0x80000000u);
    return (float)(c.d - D(0x800F4338u));
}

static void time_up(void) {
    if (func_8000C6E4() == 0)
        return;
    uint32_t m = MGR;
    if (W(m + 0x2B0) != 0)
        return;
    if (W(m + 0x2D8D0) != 0)
        return;
    W(m + 0x2D8D4) = 1;
    if (W(m + 0x2D8A8) != 0) {
        func_80003604(W(m + 0x2D884), 0x102, 4, 0);
        return;
    }
    uint8_t snd[8];
    func_800607F4(W(m + 0x2D88C));
    m = MGR;
    float base = F(0x800F4330u);
    float best = base;
    uint32_t lead = 0, flagged = 0x42, member = 0x42;
    uint32_t teams = B(m + 0x2D875);
    for (uint8_t t = 0; t < teams; t++) {
        uint32_t tm = m + t * 0x38;
        float sum = base;
        for (uint8_t j = 0; j < B(tm + 0x2D521); j++) {
            uint32_t pl = W(tm + 0x2D528 + j * 4);
            sum = sum + F(pl + 0x87E0);
            if (member == 0x42 && W(pl + 0xB388) == 1)
                member = j;
        }
        sum = sum / s2f(B(tm + 0x2D521));
        if (flagged == 0x42 && W(tm + 0x2D524) != 0)
            flagged = t;
        if (sum > best) {
            lead = t;
            best = sum;
        } else if (sum == best) {
            lead = 0x42;
        }
    }
    uint32_t sel = MGR + 0x2D528 + flagged * 0x38 + member * 4;
    B(W(sel) + 0xB3F3) = lead;
    uint32_t fps = FPS;
    H(W(MGR + 0x2D528 + flagged * 0x38 + member * 4) + 0xB3EA) = fps * 3;
    uint32_t hud = W(MGR + 0x2D88C);
    func_8005FB44(hud, 0x800F432Cu, func_8000FFD4(0x94), 0, 1, F(0x800F4340u), F(0x800F4344u));
    for (uint8_t i = 0; i < B(MGR + 0x2D874); i++) {
        uint32_t o = SLOT(MGR, i);
        if (W(o + 0xB388) != 0 && B(o + 0xB383) == 9)
            func_80044B7C(o + 0x8770, 0);
    }
    func_8007B878(snd, W(MGR + 0x2D894), 3);
    func_8007C2F0(snd);
    m = MGR;
    for (uint8_t i = 0; i < B(m + 0x2D874); i++)
        W(m + i * 0xB400u + 0xB900) |= 0x80;
}

static void round_end(uint32_t draw, uint32_t winner) {
    func_80046B44();
    func_8002E96C(W(MGR + 0x2D87C));
    for (uint8_t i = 0; i < B(MGR + 0x2D874); i++) {
        uint32_t o = SLOT(MGR, i);
        func_8003BBE0(o + 0x93C);
        uint32_t w = W(o + 0xB3E0), f = W(o + 0x8730);
        W(o + 0xB3E0) = w & ~0x40u;
        W(o + 0x8730) = f & ~0x4000u;
        func_80044B7C(o + 0x8770, 0);
        if (B(o + 0x8740) == 0x32)
            func_80035480(o + 0x93C, 0x34);
        W(MGR + i * 0xB400u + 0xB900) |= 0x80;
    }
    uint32_t m = MGR;
    if (draw == 0) {
        for (uint8_t i = 0; i < B(m + 0x2D874); i++) {
            uint32_t o = SLOT(m, i);
            if (B(o + 0xB380) == (uint8_t)winner)
                W(o + 0xB3E0) |= 0x100;
            else
                W(o + 0xB3E0) |= 0x200;
        }
    } else {
        for (uint8_t i = 0; i < B(m + 0x2D874); i++)
            W(SLOT(m, i) + 0xB3E0) |= 0x400;
    }
}

static void round_start(void) {
    uint32_t m = MGR;
    uint8_t snd[8];
    H(W(m + 0x2D878) + 0x20C) = 0xFFFF;
    NOINTRO = 0;
    if (B(W(m + 0x518) + 0x5BD) == 0xA)
        func_8002C118(W(m + 0x2D878));
    uint32_t won = 0, lost = 0;
    for (uint8_t i = 0; i < B(MGR + 0x2D874); i++) {
        uint32_t base = MGR;
        uint32_t pl = SLOT(base, i);
        uint32_t team = base + B(pl + 0xB380) * 0x38 + 0x2D520;
        func_800492B8(pl + 0xB054);
        func_8003E8D4(pl + 0x8800);
        func_8003E8E0(pl + 0x8800, 0, 4);
        W(pl + 0xB3E0) &= ~0x40u;
        func_80044B7C(pl + 0x8770, 0);
        W(pl + 0x8730) &= ~0x804000u;
        func_800466EC(pl + 0x87F0);
        func_800433A4(pl);
        H(pl + 0x8734) = 0;
        W(pl + 0xB3E0) &= ~0x180000u;
        func_80046D38(pl + 0x87BC);
        uint32_t w = W(pl + 0xB3E0);
        F(pl + 0xB378) = F(0x800F4330u);
        W(pl + 0xB3E0) = w & ~0x40000u;
        if (B(W(MGR + 0x518) + 0x5BF) != 2)
            W(pl + 0xB388) = 1;
        W(pl + 0xB38C) = 1;
        if (W(pl + 0xB388) != 0)
            func_800407BC(pl);
        if (B(pl + 0xB3F1) == 0xC7 && B(W(MGR + 0x518) + 0x5BF) != 2)
            B(pl + 0xB3F1) = func_8002B2E8(W(MGR + 0x2D878), pl + 0xB330, pl + 0xB33C, 1, 1);
        uint32_t m2 = MGR;
        if (B(W(m2 + 0x518) + 0x5BE) == 0 && W(m2 + 0x2B4) != 0 && (W(m2 + 0x16D00) & 0x100))
            NOINTRO = 1;
        B(team + 0x25) = 5;
        w = W(pl + 0xB3E0);
        if (w & 0x100) {
            if (NOINTRO != 0) {
                H(pl + 0xB3E4) = 0;
            } else {
                uint32_t f = FPS;
                H(pl + 0xB3E4) = f * 3 + ((lost * f) >> 1);
                lost = (uint8_t)(lost + 1);
            }
            uint8_t held = B(pl + 0xB3F1);
            if (held != 0xC7) {
                func_8002B37C(W(MGR + 0x2D878), held);
                B(pl + 0xB3F1) = 0xC7;
            }
        } else if (w & 0x200) {
            uint32_t f = FPS;
            H(pl + 0xB3E4) = (f >> 1) + ((won * f) >> 1);
            if (B(W(MGR + 0x518) + 0x5BF) != 2)
                won = (uint8_t)(won + 1);
            uint32_t m3 = MGR;
            if (B(m3 + 0x2D874) == 2 && B(m3 + 0xB8A3) != B(m3 + 0x16CA3)) {
                func_8007B90C(snd, W(m3 + 0x2D894), 5, B(pl + 0xB383));
                func_8007C2F0(snd);
            } else if (B(W(MGR + 0x518) + 0x5BF) == 2 && W(pl + 0xB388) != 0) {
                func_8007B90C(snd, W(MGR + 0x2D894), 5, B(pl + 0xB383));
                func_8007C2F0(snd);
            } else if (won == 1) {
                func_8007B878(snd, W(MGR + 0x2D894), 5);
                func_8007C2F0(snd);
            }
            if (B(pl + 0xB381) == 0) {
                uint32_t m4 = MGR;
                uint8_t tc = B(m4 + 0x2D875);
                uint32_t name;
                int id;
                if (tc == 2) {
                    if (tc == B(m4 + 0x2D874) || B(W(m4 + 0x518) + 0x5BF) == 2)
                        name = func_8004472C(pl);
                    else
                        name = func_80044794(pl);
                    id = 0x47;
                } else {
                    name = 0x800F432Cu;
                    id = 0xD5;
                }
                uint32_t s = func_8000FFD4(id);
                func_8005FB44(W(MGR + 0x2D88C), name, s, 0, 1, F(0x800F4340u), F(0x800F4344u));
            }
        } else if (w & 0x400) {
            if (B(pl + 0xB380) == 0) {
                uint32_t f = FPS;
                H(pl + 0xB3E4) = H(0x800FC962u) + (won * f) / 3;
                won = (uint8_t)(won + 1);
            } else {
                uint32_t f = FPS;
                H(pl + 0xB3E4) = f + f + (lost * f) / 3;
                lost = (uint8_t)(lost + 1);
            }
        }
    }
    for (uint8_t t = 0; t < B(MGR + 0x2D875); t++)
        func_80048218(MGR + 0x2D520 + t * 0x38);
    m = MGR;
    H(m + 0xB908) = FPS * 0x14;
    func_8002EBCC(W(MGR + 0x2D87C), 0);
    func_8002EBCC(W(MGR + 0x2D87C), 1);
    func_8002EBCC(W(MGR + 0x2D87C), 2);
    func_8002EBCC(W(MGR + 0x2D87C), 3);
    m = MGR;
    W(W(m + 0x2D87C) + 0x1FF4) = 0;
    if (B(W(m + 0x518) + 0x5BD) == 0xA) {
        func_8007B7F4(snd, W(m + 0x2D894), 2);
        func_8007C2F0(snd);
    }
    m = MGR;
    if (W(m + 0xB900) & 0x400) {
        uint32_t hud = W(m + 0x2D88C);
        func_8005FB44(hud, 0x800F432Cu, func_8000FFD4(0x1C), 1, 1, F(0x800F4340u), F(0x800F4344u));
        func_8007B878(snd, W(MGR + 0x2D894), 1);
        func_8007C2F0(snd);
        func_8002BE8C(W(MGR + 0x2D878), F(0x800F4348u));
    } else {
        func_8002BE8C(W(m + 0x2D878), F(0x800F434Cu));
    }
}

void func_8003FBB4(uint32_t ev, uint32_t a, uint32_t b) {
    if (ev == 0x105)
        round_start();
    else if (ev == 0x104)
        round_end(a, b);
    else if (ev == 0x106)
        time_up();
}
}
