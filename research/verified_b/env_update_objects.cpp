// CEnvironment object update (0x80031FBC): runs the 50 breakable scenery objects (+0x22AC, 0x1BB0 bytes each) by
// state +0x1BA4: 1 fade in, 2 regrow (appear sound at tick 20, ambient sounds by arena at tick 70), 3 standing by
// owner mode +0x1BA7 (0 shake when touched, 1 spin and expire, 2 trap: hurt / shock / launch a player that comes
// close), 4 settle timer, 5 carried timer then shatter, 6 / 7 flying or sliding (axis spin, gravity, collision with
// the arena (0x8002C414) and players (0x800053F8), bounce off walls, land, break on impact), 8 / 0xD debris pieces
// fall and fade, 9 regrow countdown, 0xA / 0xB sink and fade. Flying objects keep their particle trail
// (0x80079B08 on +0x1058); every other state clears its emitter (+0x1120).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SB(a) (*(volatile int8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F0000u + (off))
#define FPS W(0x800FC960u)
#define GRAV F(0x801A5C20u)
#define GRAV2 F(0x801A5C24u)
#define SFX W(MGR + 0x2D888)
#define NPLAYERS B(MGR + 0x2D874)
#define ARENA B(W(MGR + 0x518) + 0x5BD)
#define PLAYER(i) (MGR + (i) * 0xB400 + 0x520)

struct Query {
    uint8_t kind, pad0, lifetime, pad1;
    float radius;
    float pos[3];
};

extern "C" {
int func_80031F18(uint8_t *env, uint32_t obj);
void func_80030E00(uint8_t *env, int i);
void func_80030E64(uint8_t *env, int i, int state, int a);
void func_8004DFCC(uint32_t sfx, int id, void *pos, int a, int b, int c, uint32_t d, float vol);
float func_800037C0(float *v);
void func_800037F8(float *v);
void func_80047C9C(uint32_t health, int a);
void func_8007B844(void *buf, uint32_t snd, int id);
void func_8007C2F0(void *buf);
uint32_t func_80004C18(int lo, int hi);
void func_80043434(uint32_t player, int dir, float k);
void func_80043C64(uint32_t player, float k);
void func_80060324(uint32_t x, int owner, int secs);
void func_80043BD0(uint32_t player, float k);
void func_8003BEC4(uint32_t anim, uint32_t pos, int a, int b, int c, float k1, float k2);
int func_8002C414(uint8_t *env, Query *q, uint32_t vel, int a, int b, int c, uint32_t *flags, int d, float *normal, int e);
float func_800810E4(float x);                                   // sqrtf
void func_80031A54(uint8_t *env, int i, uint32_t pos, float r);
int func_80031260(uint8_t *env, uint32_t pos, float r);
int func_800053F8(Query *q, uint32_t vel, uint32_t body, int a);
void func_80042CB0(uint32_t player, uint32_t obj, int i);
int func_80031410(uint8_t *env, int i);
void func_80079B08(uint32_t pos, uint32_t burst);

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline float fnmadds(float a, float b, float c) {
    float r;
    __asm__("fnmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline float speed(uint32_t o) {
    float vy = F(o + 0x1B64), vx = F(o + 0x1B60), vz = F(o + 0x1B68);
    return func_800810E4(fmadds(vz, vz, fmadds(vx, vx, vy * vy)));
}

static inline void move(uint32_t o) {
    float x = F(o + 0x1B6C) + F(o + 0x1B60), y = F(o + 0x1B70) + F(o + 0x1B64), z = F(o + 0x1B74) + F(o + 0x1B68);
    F(o + 0x1B6C) = x;
    F(o + 0x1B70) = y;
    F(o + 0x1B74) = z;
}

static inline void hit_players(uint32_t o) {
    for (uint8_t p = 0; p < NPLAYERS; p++) {
        uint32_t pl = PLAYER(p);
        if (W(pl + 0xB388) != 0)
            func_8003BEC4(pl + 0x93C, o + 0x1B6C, 1, 0, 0, K(0x37D4), K(0x37DC));
    }
}

void func_80031FBC(uint8_t *env) {
    float spin = K(0x37D8), drag = K(0x37EC), lift = K(0x3808), zero = K(0x37C0);
    for (int i = 0; i != 50; i = (uint8_t)(i + 1)) {
        uint32_t o = (uint32_t)env + 0x22AC + i * 0x1BB0;
        uint8_t st = B(o + 0x1BA4);
        switch (st) {
        case 1: {
            uint8_t a = B(o + 0x1BAC) + 5;
            B(o + 0x1BAC) = a;
            if (a > 0x7E) {
                B(o + 0x1BAC) = 0x7F;
                B(o + 0x1BA4) = 3;
            }
            break;
        }
        case 4: {
            uint32_t t = W(o + 0x1BA0) + 1;
            W(o + 0x1BA0) = t;
            if (t > FPS)
                B(o + 0x1BA4) = 3;
            break;
        }
        case 2: {
            uint8_t t = B(o + 0x1BAD) + 1;
            B(o + 0x1BAD) = t;
            if (t == 0x14) {
                func_8004DFCC(SFX, 0x27, (void *)(o + 0x1B6C), 0, 0, W(W(o + 0x1B94) + 0x70) != 0 ? 7 : 5, 0, K(0x37C0));
            } else if (t == 0x46) {
                B(o + 0x1BA4) = 3;
                if (ARENA == 0 && B(W(o + 0x1B94) + 0x85) == 7)
                    func_8004DFCC(SFX, 0x30, 0, 0, 0, 0, o, K(0x37C0));
                if (ARENA == 8 && B(W(o + 0x1B94) + 0x85) == 6)
                    func_8004DFCC(SFX, 0x32, 0, 0, 0, 0, o, K(0x37C0));
                if (ARENA == 1 && B(W(o + 0x1B94) + 0x85) == 8)
                    func_8004DFCC(SFX, 0x34, 0, 0, 0, 0, o, K(0x37C0));
            }
            break;
        }
        case 9: {
            uint8_t t = B(o + 0x1BAD) + 1;
            B(o + 0x1BAD) = t;
            if (t == 0x14)
                func_80030E00(env, i);
            break;
        }
        case 3:
            switch (B(o + 0x1BA7)) {
            case 1: {
                uint32_t fps = FPS;
                F(o + 0x1B7C) = F(o + 0x1B7C) + K(0x37C4);
                uint32_t t = W(o + 0x1BA0) + 1;
                W(o + 0x1BA0) = t;
                if (t >= fps * 15) {
                    B(o + 0x1BA4) = 9;
                    B(o + 0x1BAC) = 0x7F;
                    B(o + 0x1BAD) = 0;
                }
                break;
            }
            case 0:
                if (func_80031F18(env, o) != 0)
                    W(o + 0x1BA0) = FPS * 0xB;
                break;
            case 2: {
                uint32_t found = 0;
                if (0 < NPLAYERS) {
                    uint8_t p = 0;
                    do {
                        uint32_t pl = PLAYER(p);
                        if (W(pl + 0xB388) != 0 && W(pl + 0xB38C) != 0) {
                            float d[3];
                            volatile float *D = d;
                            D[0] = F(pl + 0xB300) - F(o + 0x1B6C);
                            D[1] = F(pl + 0xB304) - F(o + 0x1B70);
                            D[2] = F(pl + 0xB308) - F(o + 0x1B74);
                            float len = func_800037C0(d);
                            uint32_t td = W(o + 0x1B94);
                            float r = (float)B(td + 0x7C);
                            if ((uint32_t)(B(td + 0x7B) - 5) <= 1)
                                r = K(0x37D0);
                            if (len <= F(0x8017D478u + B(pl + 0xB383) * 0xD8) + r)
                                found = pl;
                        }
                        p++;
                    } while (p < NPLAYERS && found == 0);
                }
                if (found != 0) {
                    switch (B(W(o + 0x1B94) + 0x7B)) {
                    case 5: {
                        uint8_t buf[16];
                        func_80047C9C(found + 0x87BC, 2);
                        func_8007B844(buf, W(MGR + 0x2D894), 0xE);
                        func_8007C2F0(buf);
                        func_80030E64(env, i, 0xC, 0);
                        break;
                    }
                    case 6: {
                        uint8_t dir = func_80004C18(0, 2);
                        if (dir == 0)
                            dir = 1;
                        func_80043434(found, dir, K(0x37D4));
                        func_80030E64(env, i, 0xC, 0);
                        break;
                    }
                    case 8:
                        func_80030E64(env, i, 8, 0);
                        func_80043C64(found, K(0x37D4));
                        break;
                    }
                } else if (B(W(o + 0x1B94) + 0x7B) != 8) {
                    uint32_t fps = FPS;
                    F(o + 0x1B7C) = F(o + 0x1B7C) + spin;
                    uint32_t t = W(o + 0x1BA0) + 1;
                    W(o + 0x1BA0) = t;
                    if (t >= fps * 10) {
                        B(o + 0x1BAD) = 0;
                        B(o + 0x1BA4) = 9;
                    }
                }
                break;
            }
            }
            break;
        case 5:
            if (func_80031F18(env, o) != 0) {
                func_80060324(W(MGR + 0x2D88C), B(o + 0x1BA5), (uint8_t)(W(o + 0x1BA0) / FPS));
                uint32_t t = W(o + 0x1BA0);
                if (t != 0) {
                    W(o + 0x1BA0) = t - 1;
                } else {
                    uint32_t pos = o + 0x1B6C;
                    if (ARENA == 7 && B(W(o + 0x1B94) + 0x85) == 6)
                        func_8004DFCC(SFX, 0x28, (void *)pos, 0, 0, 1, 0, K(0x37C0));
                    else
                        func_8004DFCC(SFX, 0x28, (void *)pos, 0, 0, 0, 0, K(0x37C0));
                    func_80043BD0(PLAYER(B(o + 0x1BA5)), K(0x37D4));
                    func_80030E64(env, i, 8, 0);
                    for (uint8_t p = 0; p < NPLAYERS; p++) {
                        if (p == B(o + 0x1BA5))
                            continue;
                        uint32_t pl = PLAYER(p);
                        if (W(pl + 0xB388) != 0)
                            func_8003BEC4(pl + 0x93C, pos, 1, 0, 0, K(0x37D4), K(0x37DC));
                    }
                }
            }
            break;
        case 6:
        case 7: {
            uint32_t td = W(o + 0x1B94);
            uint8_t bits = B(td + 0x7A);
            uint32_t axis = bits & 7;
            if (axis != 0 && st == 6) {
                int rate;
                switch (bits >> 6) {
                case 0: rate = 2; break;
                case 1: rate = 0xF; break;
                case 2: rate = 0x1E; break;
                default: rate = 0; break;
                }
                if (!(B(td + 0x7A) & 0x18))
                    rate = (int8_t)(-rate);
                if (axis == 1) {
                    F(o + 0x1B7C) = zero;
                    F(o + 0x1B80) = zero;
                    F(o + 0x1B78) = F(o + 0x1B78) + (float)rate;
                } else if (axis == 2) {
                    F(o + 0x1B78) = zero;
                    F(o + 0x1B80) = zero;
                    F(o + 0x1B7C) = F(o + 0x1B7C) + (float)rate;
                } else if (axis == 3) {
                    F(o + 0x1B78) = zero;
                    F(o + 0x1B7C) = zero;
                    F(o + 0x1B80) = F(o + 0x1B80) + (float)rate;
                }
            }
            Query q;
            volatile uint8_t *QB = (volatile uint8_t *)&q;
            volatile float *QF = q.pos;
            if (B(o + 0x1BAB) != 0) {
                QB[0] = 0xA;
            } else {
                uint8_t k = B(W(o + 0x1B94) + 0x7B);
                QB[0] = k > 9 ? 9 : (k >= 5 ? 0xB : 9);
            }
            QB[2] = B(o + 0x1BAA);
            *(volatile float *)&q.radius = (float)B(W(o + 0x1B94) + 0x7C);
            ((volatile uint32_t *)QF)[0] = W(o + 0x1B6C);
            ((volatile uint32_t *)QF)[2] = W(o + 0x1B74);
            ((volatile uint32_t *)QF)[1] = W(o + 0x1B70);
            uint32_t pos = o + 0x1B6C;
            uint32_t flags = 0;
            int hit = 0;
            uint8_t mode = B(o + 0x1BA7);
            if (mode == 2) {
                float vy = F(o + 0x1B64) + GRAV;
                F(o + 0x1B64) = vy;
                if (vy < K(0x37E8))
                    F(o + 0x1B64) = K(0x37E8);
                uint8_t t = B(o + 0x1BAD);
                if (t != 0) {
                    t++;
                    B(o + 0x1BAD) = t;
                    if (t > 0x1E)
                        B(o + 0x1BAD) = 0;
                }
                if (B(W(o + 0x1B94) + 0x7B) != 8)
                    F(o + 0x1B7C) = F(o + 0x1B7C) + spin;
                F(o + 0x1B60) = F(o + 0x1B60) * drag;
                F(o + 0x1B68) = F(o + 0x1B68) * drag;
                uint32_t saved[3];
                volatile uint32_t *SV = saved;
                SV[0] = W(o + 0x1B60);
                SV[2] = W(o + 0x1B68);
                SV[1] = W(o + 0x1B64);
                float normal[3];
                volatile float *N = normal;
                hit = func_8002C414(env, &q, o + 0x1B60, 0, 0, 0, &flags, 0, normal, 0);
                int stop = 0;
                float v = F(o + 0x1B64);
                int slow = v < zero ? -v <= K(0x37F0) : v <= K(0x37F0);
                if (slow) {
                    uint32_t c = W(o + 0x1BA0) + 1;
                    W(o + 0x1BA0) = c;
                    if (c >= FPS >> 1)
                        stop = 1;
                } else {
                    W(o + 0x1BA0) = 0;
                }
                if (hit != 0) {
                    if (B(o + 0x1BAD) == 0)
                        B(o + 0x1BAD) = 1;
                    float ny = N[1];
                    int flat = ny < zero ? -ny >= K(0x37F4) : ny >= K(0x37F4);
                    if (flat) {
                        stop = 1;
                    } else {
                        float s = speed(o);
                        float uy = F(o + 0x1B64) / s, ux = F(o + 0x1B60) / s, uz = F(o + 0x1B68) / s;
                        float nx = N[0], nz = N[2];
                        float d = fnmadds(uz, nz, fmadds(ux, nx, uy * ny));
                        float rz = d * nz, rx = d * nx, ry = d * ny;
                        rx = rx + rx;
                        ry = ry + ry;
                        rz = rz + rz;
                        rx = rx + ux;
                        ry = ry + uy;
                        rz = rz + uz;
                        F(o + 0x1B68) = rz * s;
                        F(o + 0x1B60) = rx * s;
                        F(o + 0x1B64) = ry * s;
                    }
                    if (speed(o) + GRAV < zero)
                        stop = 1;
                }
                if (stop) {
                    uint32_t td2 = W(o + 0x1B94);
                    if (B(td2 + 0x7B) == 8) {
                        uint32_t f = flags & 0x10;
                        if (f == 0) {
                            F(o + 0x1B60) = zero;
                            F(o + 0x1B64) = zero;
                            F(o + 0x1B68) = zero;
                            B(o + 0x1BA4) = 4;
                            W(o + 0x1BA0) = f;
                            func_80031A54(env, i, pos, q.radius);
                        } else {
                            W(o + 0x1B60) = SV[0];
                            W(o + 0x1B68) = SV[2];
                            W(o + 0x1B64) = SV[1];
                            func_80030E64(env, func_80031260(env, pos, q.radius), 8, 0);
                        }
                    } else {
                        F(o + 0x1B60) = zero;
                        B(o + 0x1BAD) = 0;
                        F(o + 0x1B64) = zero;
                        F(o + 0x1B68) = zero;
                        B(o + 0x1BA4) = B(td2 + 0x7B) == 9 ? 9 : 3;
                    }
                }
                move(o);
                if (F(o + 0x1B70) < K(0x37F8))
                    func_80030E64(env, i, 0xC, 0);
                if (B(W(o + 0x1B94) + 0x7B) != 8)
                    F(o + 0x1B7C) = F(o + 0x1B7C) + spin;
            } else if (mode == 3) {
                int done = 0;
                for (uint8_t p = 0; p < NPLAYERS; p++) {
                    if (done)
                        continue;
                    uint32_t pl = PLAYER(p);
                    if (W(pl + 0xB388) == 0)
                        continue;
                    if (ARENA == 2 && B(W(o + 0x1B94) + 0x85) == 9) {
                        float g = GRAV2;
                        float vy = F(o + 0x1B64) + (g + g);
                        F(o + 0x1B64) = vy;
                        if (vy < K(0x37FC))
                            F(o + 0x1B64) = K(0x37FC);
                    } else {
                        float vy = F(o + 0x1B64) + GRAV2;
                        F(o + 0x1B64) = vy;
                        if (vy < K(0x3800))
                            F(o + 0x1B64) = K(0x3800);
                    }
                    int touch = func_800053F8(&q, o + 0x1B60, pl + 0xAFCC, 0);
                    if (touch != 0)
                        func_80042CB0(pl, o, i);
                    else
                        hit = func_8002C414(env, &q, o + 0x1B60, 0, 0, 0, &flags, 0, (float *)0, 0);
                    move(o);
                    if (hit != 0 && !(flags & 8))
                        func_80030E64(env, i, 8, 0);
                    if (touch != 0 && W(W(o + 0x1B94) + 0x6C) == 0) {
                        done = 1;
                        func_80030E64(env, i, 8, 0);
                    }
                }
            } else {
                int touched = 0;
                uint8_t who = 0xFF;
                for (uint8_t p = 0; p < NPLAYERS; p++) {
                    if (p == B(o + 0x1BA5))
                        continue;
                    uint32_t pl = PLAYER(p);
                    if (W(pl + 0xB388) != 0 && func_800053F8(&q, o + 0x1B60, pl + 0xAFCC, 0) != 0) {
                        touched = 1;
                        who = p;
                    }
                }
                uint32_t flags2 = 0;
                float out[3];
                if (touched) {
                    func_80042CB0(PLAYER(who), o, i);
                    if (ARENA == 1 && B(W(o + 0x1B94) + 0x85) == 0)
                        func_8004DFCC(SFX, 0x28, (void *)pos, 0, 0, 0, 0, K(0x37C0));
                } else {
                    if (B(o + 0x1BA4) == 6)
                        *(volatile float *)&q.radius = q.radius * K(0x3804);
                    hit = func_8002C414(env, &q, o + 0x1B60, 0, 0, 0, &flags2, 0, out, touched);
                }
                int shattered = 0;
                int other = func_80031410(env, i);
                if (other != 0x63) {
                    shattered = 1;
                    func_80030E64(env, other, 8, 0);
                }
                float vy = F(o + 0x1B64);
                float x = F(o + 0x1B6C) + F(o + 0x1B60), y = F(o + 0x1B70) + vy, z = F(o + 0x1B74) + F(o + 0x1B68);
                uint8_t st2 = B(o + 0x1BA4);
                F(o + 0x1B6C) = x;
                F(o + 0x1B70) = y;
                F(o + 0x1B74) = z;
                if (st2 == 6)
                    F(o + 0x1B64) = vy + GRAV;
                if (!touched && hit == 0 && !shattered)
                    break;
                func_80030E64(env, i, 8, 0);
                if (hit != 0) {
                    uint32_t td2 = W(o + 0x1B94);
                    int8_t snd = SB(td2 + 0x83);
                    if (snd != -1 && !(flags2 & 0x10) && snd <= 5)
                        func_8004DFCC(SFX, 0x24, (void *)pos, 1, 0, B(td2 + 0x83), (uint32_t)out, K(0x37C0));
                }
                if (func_80031F18(env, o) == 0)
                    break;
                float at[3];
                volatile float *AT = at;
                volatile uint32_t *ATW = (volatile uint32_t *)at;
                ATW[0] = W(pos);
                ATW[1] = W(pos + 4);
                ATW[2] = W(pos + 8);
                if (touched) {
                    func_8003BEC4(MGR + B(o + 0x1BA5) * 0xB400 + 0xE5C, pos, 1, 0, 0, K(0x37D4), K(0x37DC));
                    uint32_t cam = W(MGR + 0x2D878) + 0x2F8;
                    float dir[3];
                    volatile float *DR = dir;
                    volatile uint32_t *DW = (volatile uint32_t *)dir;
                    DW[0] = W(cam);
                    DW[1] = W(cam + 4);
                    DW[2] = W(cam + 8);
                    DR[0] = DR[0] - AT[0];
                    DR[1] = DR[1] - AT[1];
                    DR[2] = DR[2] - AT[2];
                    func_800037F8(dir);
                    float ax = fmadds(DR[0], lift, AT[0]), ay = fmadds(DR[1], lift, AT[1]), az = fmadds(DR[2], lift, AT[2]);
                    AT[0] = ax;
                    AT[1] = ay;
                    AT[2] = az;
                }
                if (ARENA == 7 && B(W(o + 0x1B94) + 0x85) == 6)
                    func_8004DFCC(SFX, 0x28, at, 0, 0, 1, 0, K(0x37C0));
                else
                    func_8004DFCC(SFX, 0x28, at, 0, 0, 0, 0, K(0x37C0));
                if (hit != 0)
                    hit_players(o);
            }
            break;
        }
        case 8:
        case 0xD: {
            uint8_t a = B(o + 0x1BAC);
            B(o + 0x1BAC) = a > 4 ? a - 4 : 0;
            if (B(o + 0x1BAC) == 0) {
                func_80030E00(env, i);
                break;
            }
            uint8_t n = B(o + 0x1BA4) == 8 ? B(W(o + 0x1B94) + 0x80) : B(W(o + 0x1B94) + 0x81);
            float floor_v = K(0x37E8), g = GRAV;
            for (uint8_t k = 0; k != n; k++) {
                uint32_t e = o + k * 0xC;
                float vy = F(e + 0x1924) + g;
                F(e + 0x1924) = vy;
                if (vy < floor_v)
                    F(e + 0x1924) = floor_v;
                F(e + 0x19B0) = F(e + 0x19B0) + F(e + 0x1920);
                F(e + 0x19B4) = F(e + 0x19B4) + F(e + 0x1924);
                F(e + 0x19B8) = F(e + 0x19B8) + F(e + 0x1928);
                F(e + 0x1A40) = F(e + 0x1A40) + F(e + 0x1AD0);
                F(e + 0x1A48) = F(e + 0x1A48) + F(e + 0x1AD8);
            }
            break;
        }
        case 0xA:
        case 0xB: {
            uint8_t a = B(o + 0x1BAC);
            B(o + 0x1BAC) = a > 2 ? a - 2 : 0;
            if (B(o + 0x1BAC) == 0) {
                func_80030E00(env, i);
                break;
            }
            if (B(o + 0x1BA4) == 0xB)
                break;
            float lim = GRAV * K(0x3810);
            float vy = F(o + 0x1B64) - K(0x380C);
            F(o + 0x1B64) = vy;
            if (vy < lim)
                F(o + 0x1B64) = lim;
            float vx = F(o + 0x1B60) * drag, vz = F(o + 0x1B68) * drag;
            float x = F(o + 0x1B6C) + vx, z = F(o + 0x1B74) + vz, y = F(o + 0x1B70) + F(o + 0x1B64);
            F(o + 0x1B6C) = x;
            F(o + 0x1B74) = z;
            F(o + 0x1B70) = y;
            F(o + 0x1B60) = vx;
            F(o + 0x1B68) = vz;
            break;
        }
        }
        if (B(o + 0x1BA4) == 6)
            func_80079B08(o + 0x1B6C, o + 0x1058);
        else
            W(o + 0x1120) = 0;
    }
}
}
