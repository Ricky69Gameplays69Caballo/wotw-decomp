// CPlayerAnim::Process (0x80039848), the per-frame animation driver of a player: copies the player's active effect
// list, runs the per-animation side effects (robot motor loop, power-up gauge, special-move charge, the knock-out
// fanfare / round loss sounds for the defeated, weapon throws), advances the frame clock (+0x7DEC, rate +0x8C4 while
// held), applies input-driven movement, knockback and arena hazards (electric floors, water, lava) to the velocity,
// chooses the next animation (0x80038EBC / 0x800394BC) and starts it, computes the displayed frame (+0x1C3C / +0x1C40
// / +0x1C42), plays frame-triggered sounds, tests the attack window against the opponent (DoesAttackConnect), sets
// the per-animation flag word +0x7E00, counts down the various timers and finally integrates the velocity into the
// player's body (0x8003C490). Returns 0 while the animation locks out movement.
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
#define OPP W(W(a + 0x848))
#define MDAT W(a + 0x84C)
#define CHAR B(MDAT + 3)
#define SND W(MGR + 0x2D894)
#define ENV W(MGR + 0x2D87C)
#define INPUT W(W(a + 0x7DF0))
#define MOVEFLAGS(an) UH(MOVES + (an) * 0xE)
#define CUR B(a + 0x7E04)

extern "C" {
int func_8007B98C(uint32_t snd, uint32_t loop);
void func_8007B90C(void *buf, uint32_t snd, int id, int chr);
void func_8007B878(void *buf, uint32_t snd, int id);
void func_8007B8AC(void *buf, uint32_t snd, int id, int voice);
void func_8007B7F4(void *buf, uint32_t snd, int id);
void func_8007C274(uint32_t loop, void *buf);
void func_8007C2F0(void *buf);
int func_8007AA0C(uint32_t snd, int chr);
uint32_t func_80044794(uint32_t player);
uint32_t func_8004472C(uint32_t player);
uint32_t func_8000FFD4(int id);
void func_8005FB44(uint32_t x, uint32_t a, uint32_t text, int b, int c, float f1, float f2);
void func_80035380(void *self);
void func_80037D40(void *self, float t);
void func_80044FBC(uint32_t carry, float *v, float k);
void func_80044B7C(uint32_t carry, int a);
void func_80046FC4(uint32_t health, float t);
void func_8003BD9C(void *self);
void *func_80082874(void *p, int c, uint32_t n);
void func_8002E9D8(uint32_t env, int who, uint32_t pos, float *a, float *b);
void func_80037CE0(void *self, float t);
void func_8002EB20(uint32_t env, int obj);
void func_8002EB40(uint32_t env, int who);
float func_800810E4(float x);
void func_80037744(void *self);
int func_8003C0AC(void *self, int a);
void func_80047590(uint32_t health, int a, float rate);
void func_80046D38(uint32_t health);
int func_80038EBC(void *self, int next);
uint64_t func_8003DBBC(uint64_t buttons, uint32_t input);
int func_800394BC(void *self, uint64_t buttons, int next);
void func_8003BBE0(void *self);
int func_80038DF0(void *self);
void func_8004580C(uint32_t carry, uint32_t victim);
void func_80043FB0(uint32_t player);
void func_8004417C(uint32_t player);
void func_80035480(void *self, int anim);                        // CPlayerAnim::StartNewAnim
int func_800AF478(uint32_t anims, int set, uint32_t cursor, int frame);
int func_80036B48(void *self);                                  // CPlayerAnim::DoesAttackConnect
void func_8004DF58(uint32_t x, uint32_t player);
void func_8004DFB0(uint32_t x, uint32_t player);
void func_800431A0(uint32_t player);
void func_8003C490(uint32_t body, float *vel, int a);
int func_8000650C(uint32_t pads, int button, int pad);
void func_8003CA64(uint32_t blend, int a);
void func_80037BF4(void *self);
void func_8002BE8C(uint32_t cam, float t);
void func_8004DFCC(uint32_t sfx, int id, void *pos, int a, uint32_t b, int c, int d, float vol);
void func_800563B0(uint32_t sfx, uint32_t pos, int lv, uint32_t power);
void func_80056300(uint32_t sfx, uint32_t pos);

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline void knock(uint32_t a, float x, float y, float z) {
    F(ME + 0xB2DC) = x;
    F(ME + 0xB2E0) = y;
    F(ME + 0xB2E4) = z;
}

static inline void throw_back(uint32_t a, int dec) {
    float v[3], tmp[3];
    volatile float *T = tmp;
    func_80082874(tmp, 0, 0xC);
    uint32_t d = W(a + 0x8A0);
    T[0] = -F(d);
    T[2] = -F(d + 8);
    volatile uint32_t *VW = (volatile uint32_t *)v, *TW = (volatile uint32_t *)tmp;
    VW[0] = TW[0];
    VW[1] = TW[1];
    VW[2] = TW[2];
    if (dec)
        UH(ME + 0xB370) = UH(ME + 0xB370) - 1;
    func_8002E9D8(ENV, B(MDAT + 2), a + 0x7DA8, v, v);
}

int Process__11CPlayerAnimfUlP5Vec3FP10PSR_MATRIX(uint8_t *self, float dt, uint64_t buttons, float *vel, uint32_t mtx) {
    uint32_t a = (uint32_t)self;
    int started = 0, result = 1, next = 0xFF, ready = 0;
    uint8_t buf[16];
    uint8_t n = B(ME + 0xB392);
    B(a + 0x838) = n;
    if (0 < n) {
        uint8_t i = 0;
        do {
            W(a + 0x83C + i * 4) = W(ME + 0xB394 + i * 4);
            i++;
        } while (i < B(a + 0x838));
    }
    uint16_t h = UH(a + 0x944);
    if ((int16_t)h > 0)
        UH(a + 0x944) = h - 1;
    if (CUR == 0x32 && H(a + 0x944) == 0 && func_8007B98C(SND, a + 0x948) == 0) {
        UH(a + 0x944) = 8;
        func_8007B90C(buf, SND, 6, CHAR);
        func_8007C274(a + 0x948, buf);
        func_8007C2F0(buf);
    }
    if (W(a + 0x938) == 0)
        UH(a + 0x934) = UH(a + 0x1C40);
    if (CUR == 7)
        F(ME + 0xB3C4) = F(ME + 0xB3C4) + K(0x3FA0) / (float)FPS;
    else
        F(ME + 0xB3C4) = K(0x3FA4);
    uint8_t limb = B(MOVES + CUR * 0xE + 0xA);
    B(a + 0x7E05) = limb;
    if (CHAR == 9 && limb != 0xFF)
        B(a + 0x7E05) = 0;
    uint32_t fps = FPS;
    W(a + 0x7DFC) = W(a + 0x7DFC) & ~0x40u;
    W(a + 0x960) = mtx;
    float step = K(0x3FA8) / (float)fps;
    int hold = fps > 0x1E ? 1 : 2;
    if ((W(ME + 0xB3E0) & 0x800) && CUR != 0x3D) {
        hold = 0;
        step = K(0x3FA4);
    }
    if (CUR == 6) {
        if (F(a + 0x7DEC) >= K(0x3FAC) && !(W(a + 0x7DFC) & 2)) {
            uint32_t m = MGR, fe = W(m + 0x518), loser;
            int sound = 0;  // 0: none, 1: fanfare (0x8007B90C id 3), 2: round-loss jingle (0x8007B878 id 0xD)
            int skip = 0;
            if (W(fe + 0x5CC) != 0) {
                loser = func_80044794(ME);
                if (B(MDAT + 1) != 0)
                    skip = 1;
                else
                    sound = 2;
            } else {
                if (B(fe + 0x5BE) == 0 || B(m + 0x2D874) == B(m + 0x2D875))
                    loser = func_8004472C(ME);
                else
                    loser = func_80044794(ME);
                uint32_t m2 = MGR;
                if ((B(m2 + 0x2D874) == 2 && B(m2 + 0xB8A3) != B(m2 + 0x16CA3)) || B(W(m2 + 0x518) + 0x5BF) == 2)
                    sound = 1;
                else if (B(MDAT + 1) != 0)
                    skip = 1;
                else
                    sound = 2;
            }
            if (!skip) {
                if (sound == 1)
                    func_8007B90C(buf, SND, 3, CHAR);
                else
                    func_8007B878(buf, SND, 0xD);
                func_8007C2F0(buf);
                if (B(MDAT + 1) == 0) {
                    uint32_t x = W(MGR + 0x2D88C);
                    func_8005FB44(x, loser, func_8000FFD4(0x43), 0, 1, K(0x3FB0), K(0x3FB4));
                }
            }
            W(a + 0x7DFC) = W(a + 0x7DFC) | 2;
        }
        if (CHAR == 9 && F(a + 0x7DEC) > K(0x3FB8) && W(a + 0x7E24) == 0) {
            W(a + 0x7E24) = 1;
            int voice = func_8007AA0C(SND, CHAR);
            if (voice != 0xC7) {
                func_8007B8AC(buf, SND, 0xD, voice);
                func_8007C274(a + 0x7E0C, buf);
                func_8007C2F0(buf);
            }
        }
    }
    func_80035380(self);
    if (MOVEFLAGS(CUR) & 0x4000)
        func_80037D40(self, K(0x3FA4));
    if ((buttons >> 36) & 1) {
        float v[3];
        volatile uint32_t *VW = (volatile uint32_t *)v;
        VW[0] = W(0x800F3F8Cu);
        VW[1] = W(0x800F3F90u);
        VW[2] = W(0x800F3F94u);
        func_80044FBC(ME + 0x8770, v, K(0x3FA0));
    }
    if ((buttons >> 19) & 1) {
        func_80044B7C(ME + 0x8770, 0);
        W(a + 0x7DFC) = W(a + 0x7DFC) | 0x40000;
    }
    if (CUR == 0x3A && !(W(ME + 0xB3E0) & 0x800)) {
        float r = K(0x3FBC);
        if (FPS <= 0x1E)
            r = r + r;
        func_80046FC4(ME + 0x87BC, r);
    }
    func_8003BD9C(self);
    if ((INPUT & 6) == 4) {
        int stop = 0;
        if (CUR == 0x11) {
            stop = 1;
        } else {
            uint32_t o = OPP;
            if (o != 0 && B(o + 0x8740) == 0x11) {
                stop = 1;
            } else if (vel[1] < K(0x3FC0)) {
                W(a + 0x7DFC) = W(a + 0x7DFC) | 0x40;
                stop = 1;
            } else if (CUR == 0xE) {
                next = 9;
            }
        }
        if (stop) {
            float z = K(0x3FA4);
            vel[2] = z;
            vel[0] = z;
            vel[1] = z;
        }
    }
    if (INPUT & 4) {
        uint32_t q = W(ME + 0xB3A8);
        W(q + 0xB3E0) = W(q + 0xB3E0) | 0x200000;
        W(W(ME + 0xB3A8) + 0xB3AC + B(MDAT + 2) * 4) = 1;
    }
    if ((W(a + 0x7DFC) & 0x10) || (MOVEFLAGS(CUR) & 0x1000)) {
        float z = K(0x3FA4);
        vel[2] = z;
        vel[0] = z;
    }
    if (((MOVEFLAGS(CUR) & 0x800) && F(a + 0x7DEC) <= K(0x3FC4) && !(W(ME + 0xB3E0) & 0x800)) || CUR == 0x1C) {
        float k = K(0x3FA0);
        if (FPS <= 0x1E)
            k = K(0x3FAC);
        float v0 = vel[0], v2 = vel[2];
        vel[0] = fmadds(F(W(a + 0x8A0)), k, v0);
        vel[2] = fmadds(F(W(a + 0x8A0) + 8), k, v2);
    }
    {
        float x = vel[0] + F(ME + 0xB2DC);
        vel[0] = x;
        float y = vel[1] + F(ME + 0xB2E0);
        vel[1] = y;
        float z = vel[2] + F(ME + 0xB2E4);
        vel[2] = z;
        x = x + F(ME + 0xAFEC);
        vel[0] = x;
        y = y + F(ME + 0xAFF0);
        vel[1] = y;
        z = z + F(ME + 0xAFF4);
        vel[2] = z;
    }
    uint8_t cur = CUR;
    if ((MOVEFLAGS(cur) & 0x100) && F(a + 0x7DEC) >= (float)(H(a + 0x7DFA) - 1) - step) {
        if (CHAR == 9 && cur == 0x40) {
            if (H(ME + 0xB370) != 0) {
                throw_back(a, 1);
                W(a + 0x7DFC) = W(a + 0x7DFC) | 8;
                func_80037CE0(self, K(0x3FD0));
                uint32_t me = ME;
                if (H(me + 0xB370) == 0) {
                    func_8002EB20(ENV, B(me + 0xB382));
                    W(a + 0x7DFC) = W(a + 0x7DFC) & ~8u;
                }
            } else if (!(W(ME + 0xB3E0) & 0x860)) {
                UH(ME + 0xB370) = FPS * 5;
                func_8002EB40(ENV, B(MDAT + 2));
                throw_back(a, 0);
                W(a + 0x7DFC) = W(a + 0x7DFC) | 8;
            }
        } else {
            W(a + 0x7DFC) = W(a + 0x7DFC) | 8;
        }
    }
    uint32_t fl = W(a + 0x7DFC);
    if (fl & 1) {
        uint8_t v = B(a + 0x92A);
        uint8_t nv = v - hold;
        B(a + 0x92A) = nv;
        F(a + 0x8C4) = K(0x3FA0) / (float)v;
        if (nv == 0)
            W(a + 0x7DFC) = fl & ~1u;
    } else if (!(fl & 8)) {
        if (CUR == 7)
            F(a + 0x7DEC) = fmadds(step, func_800810E4(dt), F(a + 0x7DEC));
        else
            F(a + 0x7DEC) = F(a + 0x7DEC) + step;
    }
    fl = W(a + 0x7DFC);
    if (!(fl & 8) && F(a + 0x7DEC) >= (float)H(a + 0x7DFA) - step - K(0x3FD4)) {
        uint8_t c = CUR;
        F(a + 0x7DEC) = K(0x3FA4);
        uint8_t nx = B(MOVES + c * 0xE + 8);
        if (nx != c || (fl & 0x40000)) {
            W(a + 0x7DFC) = fl & ~0x40000u;
            next = nx;
        } else if (W(ME + 0xB3E0) & 0x8000) {
            next = 0x45;
        }
        if (CUR == 6 && (W(a + 0x7DFC) & 0x10)) {
            uint32_t md = MDAT;
            uint32_t slot = MGR + B(md) * 0x38 + 0x2D520;
            uint8_t cnt = B(slot + 1);
            if (cnt <= 1) {
                func_80037744(self);
            } else {
                ready = 1;
                uint8_t mine = B(md + 1);
                for (uint8_t k = 0; k < cnt; k++)
                    if (k != mine && B(W(slot + 8 + k * 4) + 0x8740) == 6)
                        ready = 0;
                if (ready) {
                    func_80037744(self);
                    if (W(W(MGR + 0x518) + 0x5CC) != 0 && B(MDAT + 1) == 1)
                        next = 0xFF;
                }
            }
        }
        W(a + 0x7DFC) = W(a + 0x7DFC) & ~0x3000u;
    }
    if (!(MOVEFLAGS(CUR) & 0x40) && B(ME + 0xB36C) != 1 && func_8003C0AC(self, 0) == 0) {
        uint32_t in = INPUT;
        if ((in & 0x40) && W(W(MGR + 0x2D888) + 0xD8 + B(MDAT + 2) * 4) == 0) {
            func_80047590(ME + 0x87BC, 0, K(0x3FD8));
            knock(a, K(0x3FA4), K(0x3FDC), K(0x3FA4));
            W(a + 0x7DF4) = W(a + 0x7DF4) | 0x1000;
        } else {
            in = INPUT;
            if (in & 0x100) {
                func_80047590(ME + 0x87BC, 0, K(0x3FD8));
                knock(a, K(0x3FA4), K(0x3FE0), K(0x3FA4));
                W(a + 0x7DF4) = W(a + 0x7DF4) | 0x10;
            } else if (in & 0x200) {
                func_80047590(ME + 0x87BC, 0, K(0x3FB8));
                W(a + 0x7DF4) = W(a + 0x7DF4) | 0x800;
            }
        }
    }
    if (INPUT & 0x800) {
        if (!(MOVEFLAGS(CUR) & 0x40) && B(ME + 0xB36C) != 1 && B(W(MGR + 0x518) + 0x5BD) == 1) {
            func_80047590(ME + 0x87BC, 0, K(0x3FE4));
            float z = K(0x3FA4);
            knock(a, z, z, z);
            W(a + 0x7DF4) = W(a + 0x7DF4) | 0x20000;
            if (CHAR == 9)
                func_80046D38(ME + 0x87BC);
        } else if ((INPUT & 0x800) && CUR != 0x19 && CUR != 0x1A && B(W(MGR + 0x518) + 0x5BD) == 6) {
            if (B(ME + 0xB36C) != 1)
                func_80047590(ME + 0x87BC, 0, K(0x3FE4));
            float z = K(0x3FA4), up = K(0x3FB8);
            uint32_t third = FPS / 3;
            knock(a, z, up, z);
            UH(a + 0x7E08) = third;
            W(a + 0x7DF4) = W(a + 0x7DF4) | 0x10;
        }
    }
    if ((INPUT & 0x400) && !(MOVEFLAGS(CUR) & 0x40)) {
        uint32_t m = MGR;
        uint8_t arena = B(W(m + 0x518) + 0x5BD);
        if (arena == 4) {
            knock(a, K(0x3FA4), K(0x3FE0), K(0x3FA4));
            if (CHAR == 9)
                func_80046D38(ME + 0x87BC);
            W(a + 0x7DF4) = W(a + 0x7DF4) | 0x10;
            func_80047590(ME + 0x87BC, 0, K(0x3FE8));
        } else if (arena == 5) {
            float z = K(0x3FA4);
            if (F(a + 0x7DE8) <= z && W(W(m + 0x2D888) + 0xD8 + B(MDAT + 2) * 4) == 0) {
                knock(a, z, K(0x3FDC), z);
                if (CHAR == 9)
                    func_80046D38(ME + 0x87BC);
                W(a + 0x7DF4) = W(a + 0x7DF4) | 0x1000;
                func_80047590(ME + 0x87BC, 0, K(0x3FE4));
            }
        }
    }
    next = func_80038EBC(self, next);
    buttons = func_8003DBBC(buttons, INPUT);
    if (!(W(a + 0x7DFC) & 0x40))
        next = func_800394BC(self, buttons, next);
    if (CUR == 0x3D) {
        if ((buttons >> 30) & 1)
            func_8003BBE0(self);
    } else if (W(ME + 0xB3E0) & 0x800) {
        next = 0xFF;
    }
    uint8_t c2;
    if ((W(ME + 0xAFF8) & 0x1010) == 0x1000) {
        c2 = CUR;
        if (c2 == 9)
            next = 0x4B;
    } else {
        c2 = CUR;
        if (c2 == 0x4B)
            next = 9;
    }
    if (next != 0xFF) {
        if (next == 0x13 && c2 == 0x31) {
            if (func_80038DF0(self) != 0 && !(W(OPP + 0xB3E0) & 0x40800)) {
                func_8004580C(ME + 0x8770, OPP);
                W(OPP + 0x8730) = W(OPP + 0x8730) | 0x100;
                uint32_t victim = OPP;
                for (uint8_t p = 0; p < B(MGR + 0x2D874); p++) {
                    uint32_t pl = MGR + p * 0xB400 + 0x520;
                    if (W(pl + 0xB388) != 0) {
                        func_80043FB0(pl);
                        if (W(pl + 0xB3A0) == victim)
                            func_8004417C(pl);
                    }
                }
            } else {
                next = 9;
            }
        }
        func_80035480(self, next);
        started = 1;
    }
    if (!started) {
        if (!(W(a + 0x7DFC) & 8)) {
            float t = F(a + 0x7DEC);
            int whole = (int)t;
            int frames = H(a + 0x7DFA);
            F(a + 0x1C3C) = t - (float)whole;
            int f0 = whole - (whole / frames) * frames;
            UH(a + 0x1C40) = f0;
            int f1 = (uint16_t)f0 + 1;
            UH(a + 0x1C42) = f1 - (f1 / frames) * frames;
        } else {
            uint16_t last = UH(a + 0x7DFA) - 1;
            UH(a + 0x1C42) = last;
            F(a + 0x1C3C) = K(0x3FA4);
            UH(a + 0x1C40) = last;
        }
    }
    if ((W(ME + 0xB3E0) & 0x200000) && CUR == 9 && B(a + 0x7E06) == 0)
        func_80037D40(self, K(0x3FA4));
    int voice = func_8007AA0C(SND, CHAR);
    if (voice != 0xC7) {
        for (;;) {
            int e = func_800AF478(a + 0x1C94, B(a + 0x927), a + 0x934, UH(a + 0x1C40));
            if (e == -1)
                break;
            if (ready != 0)
                continue;
            W(a + 0x7E30) = 1;
            func_8007B8AC(buf, SND, e, voice);
            func_8007C274(a + 0x958, buf);
            func_8007C2F0(buf);
        }
    }
    W(a + 0x938) = 0;
    {
        uint8_t w = B(MOVES + CUR * 0xE + 0xB);
        uint32_t c = w + CHAR * 0x13;
        uint8_t hi = B(0x8017CE99u + c), lo = B(0x8017CDC8u + c);
        if (w != 0 && !(W(ME + 0xB3E0) & 0x800) && UH(a + 0x1C40) >= lo && UH(a + 0x1C40) <= hi &&
            !(W(a + 0x7DFC) & 0x20) && func_80036B48(self) != 0) {
            W(a + 0x7DFC) = W(a + 0x7DFC) | 0x20;
            uint32_t o = OPP;
            if (B(o + 0xB3EC) != 0)
                func_8004DF58(o + 0x62C, ME);
            uint32_t me = ME;
            if (B(me + 0xB3EC) != 0) {
                func_8004DFB0(me + 0x62C, OPP);
                uint32_t me2 = ME;
                if (B(me2 + 0xB3EC) != 0)
                    F(me2 + 0x900) = K(0x3FA4);
            }
        }
    }
    {
        uint8_t c = CUR;
        if ((uint32_t)(c - 0xC) <= 2 || c == 0x48) {
            float k = K(0x3FEC);
            float x = vel[0] * k, z = vel[2] * k;
            vel[0] = x;
            vel[2] = z;
        }
    }
    B(a + 0x929) = 1 - B(a + 0x929);
    uint32_t f2;
    if ((MOVEFLAGS(CUR) & 0x20) || (W(a + 0x7DFC) & 0x10)) {
        f2 = W(a + 0x7DFC);
        result = 0;
    } else {
        f2 = W(a + 0x7DFC);
    }
    if ((uint32_t)(CUR - 0x10) <= 1)
        W(a + 0x7DFC) = f2 | 0x100;
    else
        W(a + 0x7DFC) = f2 & ~0x100u;
    {
        float s = K(0x3FF0) / (float)FPS;
        float x = vel[0], y = vel[1], z = vel[2] * s;
        x = x * s;
        vel[2] = z;
        y = y * s;
        vel[0] = x;
        vel[1] = y;
    }
    int free_move = 1;
    if ((W(ME + 0xB3E0) & 0x2004) || W(MGR + 0x2D548 + B(MDAT) * 0x38) != 0)
        free_move = 0;
    if (free_move) {
        func_800431A0(ME);
        func_8003C490(ME + 0xAFB8, vel, 0);
    } else {
        func_8003C490(ME + 0xAFB8, vel, 1);
    }
    uint16_t bits = 0;
    int setbits = 1;
    switch (CUR) {
    case 0x16: case 0x32: case 0x3B: bits = 1; break;
    case 0x14: case 0x15: setbits = F(a + 0x7DEC) == K(0x3FA4); bits = 0x10; break;
    case 7: case 8: bits = 2; break;
    case 0xC: {
        float x = F(ME + 0xB31C);
        uint16_t fr = UH(a + 0x1C40);
        if (x <= K(0x3FF4) && x >= K(0x3FF8) && fr > 3)
            bits = 0x20;
        else
            bits = (int)fr < H(a + 0x7DFA) - 10 ? 4 : 0x20;
        break;
    }
    case 0xD: setbits = (int)UH(a + 0x1C40) <= H(a + 0x7DFA) - 5; bits = 0x84; break;
    case 0x48: setbits = (int)UH(a + 0x1C40) <= H(a + 0x7DFA) - 5; bits = 4; break;
    case 0x40: case 0x41: bits = 0x800; break;
    default: setbits = 0; break;
    }
    if (setbits)
        UH(a + 0x7E00) = UH(a + 0x7E00) | bits;
    h = UH(a + 0x7E02);
    if ((int16_t)h > 0)
        UH(a + 0x7E02) = h - 1;
    if (B(ME + 0xB3EC) != 0 && CUR == 6 && F(a + 0x7DEC) > K(0x3FE0)) {
        for (uint8_t p = 0; p < B(MGR + 0x2D874); p++) {
            uint32_t m = MGR, pb = m + p * 0xB400;
            if (B(pb + 0xB90C) == 0 && func_8000650C(W(m + 0x4FC), 0x10, B(pb + 0xB8A4)) != 0)
                UH(a + 0x7E00) = UH(a + 0x7E00) | 0x200;
        }
    }
    if (INPUT & 8)
        UH(a + 0x7E00) = UH(a + 0x7E00) | 8;
    if (INPUT & 0x10)
        UH(a + 0x7E00) = UH(a + 0x7E00) | 0x40;
    func_8003CA64(a + 0x850, (W(a + 0x7DFC) & 0x20000) ? 1 : 0);
    uint8_t t = B(a + 0x7E06);
    if (t != 0) {
        B(a + 0x7E06) = t - 1;
        func_80037BF4(self);
    }
    t = B(a + 0x93C);
    if (t != 0) {
        t = t - 1;
        B(a + 0x93C) = t;
        if (t == 0)
            func_8002BE8C(W(MGR + 0x2D878), K(0x3FFC));
    }
    W(a + 0x930) = 1;
    {
        float x = F(a + 0x7DE8);
        if (x > K(0x3FA4))
            F(a + 0x7DE8) = x - K(0x3FA0) / (float)FPS;
    }
    {
        uint8_t w = B(MOVES + CUR * 0xE + 0xB);
        if (w != 0) {
            uint32_t md = MDAT;
            if (B(0x8017CF6Au + w + B(md + 3) * 0x13) == UH(a + 0x1C40) && !(W(a + 0x7DFC) & 0x800)) {
                func_8004DFCC(W(MGR + 0x2D888), 8, 0, B(md + 2), W(a + 0x960), w, 0, K(0x4000));
                W(a + 0x7DFC) = W(a + 0x7DFC) | 0x800;
            }
        }
    }
    h = UH(a + 0x7E08);
    if ((int16_t)h > 0) {
        h = h - 1;
        UH(a + 0x7E08) = h;
        if ((int16_t)h == 0) {
            func_8007B7F4(buf, SND, 0xF);
            func_8007C2F0(buf);
            UH(a + 0x7E08) = 0xFFFF;
        }
    }
    h = UH(a + 0x93E);
    if ((int16_t)h > 0) {
        h = h - 1;
        UH(a + 0x93E) = h;
        if ((int16_t)h == 0) {
            uint32_t m = MGR;
            UH(a + 0x93E) = 0xFFFF;
            func_800563B0(W(m + 0x2D888), a + 0x7D60 + B(a + 0x940) * 0xC, B(a + 0x941), W(ME + 0x87D8));
        }
    }
    uint32_t g = W(0x8017CDC0u) + 1;
    W(0x8017CDC0u) = g;
    if (g == 5)
        W(0x8017CDC0u) = 0;
    if (CUR == 0x36 && (float)H(a + 0x7DFA) - F(a + 0x7DEC) < K(0x4004) && W(0x8017CDC0u) == 0)
        func_80056300(W(MGR + 0x2D888), ME + 0xB300);
    int grounded = (MOVEFLAGS(CUR) & 0x2000) ? 1 : 0;
    uint32_t o = OPP;
    if (o != 0) {
        uint8_t oa = B(o + 0x8740);
        if (oa == 0xE || oa == 0x4B || oa == 0x17 || oa == 9)
            grounded = 0;
    }
    if (grounded)
        B(ME + 0xAFCD) = B(ME + 0xAFCD) | 1;
    else
        B(ME + 0xAFCD) = B(ME + 0xAFCD) & 0xFE;
    return result;
}
}
