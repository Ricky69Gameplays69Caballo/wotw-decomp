// CPlayer::Reset (0x8003EF28): drops the held object, places the player on its start spot -- spaced along a pair
// of spawn points (manager table +0x4BC) by slot for team games (2 / 3 / 4 teams, the fixed-pair layout at
// 0x8017F35C when the level asks for it, or 0x8017F358 for 3- and 4-team games), or at the fixed duel spots /
// 0x8017F364 spawn for small games -- faces it forward, copies it to the position (lifted by the collision radius),
// re-aims the camera, zeroes velocities, rebuilds both model matrices from 0x800FB580 and resets every sub-object
// and the per-round state fields.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define D(a) (*(volatile double *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_800037F8(uint32_t v);   // normalise
void func_80043F78(uint8_t *self);
void func_80043924(uint8_t *self);
void func_8003665C(uint32_t anim);
void func_80049428(uint32_t combat);
void func_80047098(uint32_t fx, int pad);
void func_800466A0(uint32_t obj, int skin, int a, int combo);
void func_8003E364(uint32_t fx, int pad);
void func_8003C460(uint32_t col);
void func_8003D3B4(uint32_t shadow);
void func_8007B9F8(uint32_t audio, uint32_t sound);

static inline float u2f(uint32_t v) {
    union {
        uint64_t u;
        double d;
    } c;
    c.u = 0x4330000000000000ull | v;
    return (float)(c.d - D(0x800F42E0u));
}

static inline float s2f(int v) {
    union {
        uint64_t u;
        double d;
    } c;
    c.u = 0x4330000000000000ull | ((uint32_t)v ^ 0x80000000u);
    return (float)(c.d - D(0x800F42F0u));
}

static inline void copy3(uint32_t dst, uint32_t src) {
    W(dst) = W(src);
    W(dst + 8) = W(src + 8);
    W(dst + 4) = W(src + 4);
}

#define SP(m, k) W((m) + 0x4BC + (k) * 4)

void func_8003EF28(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    B(p + 0xB3F1) = 0xC7;
    uint32_t m = MGR;
    uint32_t n = B(m + 0x2D874);
    float dx, dy, dz;
    if (n > 2 && B(W(m + 0x518) + 0x5BF) != 2) {
        uint32_t lvl = W(m + 0x518);
        uint8_t tc = B(m + 0x2D875);
        uint8_t t = B(p + 0xB380);
        if (W(lvl + 0x5CC) != 0) {
            uint32_t a = B(0x8017F35Cu + t * 2), b = B(0x8017F35Cu + t * 2 + 1);
            float s = u2f(B(p + 0xB381)) * F(0x800F42E8u);
            dx = (F(SP(m, b)) - F(SP(m, a))) * s;
            dy = (F(SP(m, b) + 4) - F(SP(m, a) + 4)) * s;
            dz = (F(SP(m, b) + 8) - F(SP(m, a) + 8)) * s;
            copy3(p + 0xB2F4, SP(m, a));
            F(p + 0xB2F4) = F(p + 0xB2F4) + dx;
            F(p + 0xB2F8) = F(p + 0xB2F8) + dy;
            F(p + 0xB2FC) = F(p + 0xB2FC) + dz;
            goto face;
        }
        if (tc == 2) {
            if (t == 0) {
                float s = u2f(B(p + 0xB381)) * F(0x800F42E8u);
                dx = (F(SP(m, 5)) - F(SP(m, 4))) * s;
                dy = (F(SP(m, 5) + 4) - F(SP(m, 4) + 4)) * s;
                dz = (F(SP(m, 5) + 8) - F(SP(m, 4) + 8)) * s;
                copy3(p + 0xB2F4, SP(m, 4));
            } else if (t == 1) {
                float ex = F(SP(m, 6)) - F(SP(m, 7));
                float ey = F(SP(m, 6) + 4) - F(SP(m, 7) + 4);
                float ez = F(SP(m, 6) + 8) - F(SP(m, 7) + 8);
                uint32_t last = m + 0x38;
                dx = ex * (s2f(B(last + 0x2D521) - (B(p + 0xB381) + 1)) * F(0x800F42E8u));
                dy = ey * (s2f(B(last + 0x2D521) - (B(p + 0xB381) + 1)) * F(0x800F42E8u));
                dz = ez * (s2f(B(last + 0x2D521) - (B(p + 0xB381) + 1)) * F(0x800F42E8u));
                copy3(p + 0xB2F4, SP(m, 7));
            } else {
                goto face;   // not reachable with two teams
            }
            goto add;
        }
        if (tc == 3) {
            if (n == 3) {
                uint32_t a = B(0x8017F358u + t), b = B(0x8017F358u + t + 1);
                float k = F(0x800F42F8u);
                dx = (F(SP(m, b)) - F(SP(m, a))) * k;
                dy = (F(SP(m, b) + 4) - F(SP(m, a) + 4)) * k;
                dz = (F(SP(m, b) + 8) - F(SP(m, a) + 8)) * k;
                copy3(p + 0xB2F4, SP(m, a));
                F(p + 0xB2F4) = F(p + 0xB2F4) + dx;
                F(p + 0xB2F8) = F(p + 0xB2F8) + dy;
                F(p + 0xB2FC) = F(p + 0xB2FC) + dz;
                goto face;
            }
            if (n != 4)
                goto face;
            uint8_t members = B(m + t * 0x38 + 0x2D521);
            if (members == 1) {
                int k = 4;
                if (t == 0) {
                } else if (t == 1) {
                    if (B(m + 0x2D521) == 2)
                        k = 6;
                    else if (B(m + 0x2D591) == 2)
                        k = 5;
                } else if (t == 2) {
                    k = 7;
                }
                copy3(p + 0xB2F4, SP(MGR, k));
                goto face;
            }
            if (members != 2)
                goto face;
            if (t == 0) {
                float ex = F(SP(m, 5)) - F(SP(m, 4));
                float ey = F(SP(m, 5) + 4) - F(SP(m, 4) + 4);
                float ez = F(SP(m, 5) + 8) - F(SP(m, 4) + 8);
                float s = u2f(B(p + 0xB381)) * F(0x800F42E8u);
                dz = ez * s;
                dx = ex * s;
                dy = ey * s;
                copy3(p + 0xB2F4, SP(m, 4));
            } else if (t == 1) {
                float ex = F(SP(m, 6)) - F(SP(m, 5));
                float h = F(0x800F42FCu);
                float hx = ex * h;
                float ey = F(SP(m, 6) + 4) - F(SP(m, 5) + 4);
                float hy = ey * h;
                float ez = F(SP(m, 6) + 8) - F(SP(m, 5) + 8);
                float hz = ez * h;
                float s = u2f(B(p + 0xB381)) * F(0x800F42E8u);
                dz = ez * s;
                dx = ex * s;
                dy = ey * s;
                copy3(p + 0xB2F4, SP(m, 5));
                F(p + 0xB2F4) = F(p + 0xB2F4) + hx;
                F(p + 0xB2F8) = F(p + 0xB2F8) + hy;
                F(p + 0xB2FC) = F(p + 0xB2FC) + hz;
            } else if (t == 2) {
                float ex = F(SP(m, 6)) - F(SP(m, 7));
                float ey = F(SP(m, 6) + 4) - F(SP(m, 7) + 4);
                float ez = F(SP(m, 6) + 8) - F(SP(m, 7) + 8);
                float s = s2f(1 - B(p + 0xB381)) * F(0x800F42E8u);
                dz = ez * s;
                dx = ex * s;
                dy = ey * s;
                copy3(p + 0xB2F4, SP(m, 7));
            } else {
                goto face;   // not reachable with three teams
            }
            goto add;
        }
        if (tc == 4)
            copy3(p + 0xB2F4, SP(m, B(0x8017F358u + t)));
        goto face;
    add:
        F(p + 0xB2F4) = F(p + 0xB2F4) + dx;
        F(p + 0xB2F8) = F(p + 0xB2F8) + dy;
        F(p + 0xB2FC) = F(p + 0xB2FC) + dz;
    face:
        F(p + 0xB2F0) = F(0x800F4300u);
        F(p + 0xB2EC) = F(0x800F4304u);
        F(p + 0xB2E8) = F(0x800F4300u);
    } else {
        uint8_t mode = B(W(MGR + 0x518) + 0x5BF);
        if (mode == 1) {
            float x, y, z;
            if (B(p + 0xB380) == 1) {
                x = F(0x800F4308u);
                y = F(0x800F430Cu);
                z = F(0x800F4310u);
            } else {
                x = F(0x800F4314u);
                y = F(0x800F4318u);
                z = F(0x800F431Cu);
            }
            F(p + 0xB2F4) = x;
            F(p + 0xB2F8) = y;
            F(p + 0xB2FC) = z;
            F(p + 0xB2F0) = F(0x800F4320u);
            F(p + 0xB2EC) = F(0x800F4304u);
            F(p + 0xB2E8) = F(0x800F4320u);
            func_800037F8(p + 0xB2E8);
        } else if (mode == 2 && B(p + 0xB380) == 1) {
            F(p + 0xB2F4) = F(0x800F4314u);
            F(p + 0xB2F8) = F(0x800F4318u);
            F(p + 0xB2FC) = F(0x800F431Cu);
            F(p + 0xB2EC) = F(0x800F4304u);
            F(p + 0xB2F0) = F(0x800F4320u);
            F(p + 0xB2E8) = F(0x800F4320u);
            func_800037F8(p + 0xB2E8);
        } else {
            uint32_t k = B(0x8017F364u + B(p + 0xB380));
            uint32_t mm = MGR;
            copy3(p + 0xB2F4, SP(mm, k));
            copy3(p + 0xB2E8, SP(mm, k) + 0xC);
        }
    }
    {
        uint8_t t = B(p + 0xB380);
        uint32_t m2 = MGR;
        if (W(m2 + 0x2D548 + t * 0x38) != 0 && t == 1 && B(W(m2 + 0x518) + 0x5BF) == 1)
            F(p + 0xB2F8) = F(0x800F4324u);
    }
    float r = F(p + 0xAFD0);
    F(p + 0xB300) = F(p + 0xB2F4);
    F(p + 0xB304) = F(p + 0xB2F8) + r;
    F(p + 0xB308) = F(p + 0xB2FC);
    func_80043F78(self);
    copy3(p + 0xB33C, p + 0xB330);
    func_80043924(self);
    for (int i = 0; i < 0x40; i += 4) {
        W(p + i) = W(0x800FB580u + i);
        W(p + 0x40 + i) = W(0x800FB580u + i);
    }
    B(p + 0x498) = 0;
    W(p + 0x80) = p;
    W(p + 0xB3E0) = 0;
    func_8003665C(p + 0x93C);
    func_80049428(p + 0x62C);
    float k4328 = F(0x800F4328u);
    W(p + 0xB3E0) |= 2;
    B(p + 0xB3F0) = 0;
    F(p + 0xB34C) = k4328;
    func_80047098(p + 0x87BC, B(p + 0xB382));
    func_800466A0(p + 0x87F0, B(p + 0xB384), 0, B(p + 0xB3EC));
    func_8003E364(p + 0x8800, B(p + 0xB382));
    func_8003C460(p + 0xAFB8);
    func_8003D3B4(p + 0xAFFC);
    float z = F(0x800F4304u);
    H(p + 0xB3EA) = 0xFFFF;
    B(p + 0xB36C) = 0x63;
    F(p + 0xB3D0) = z;
    B(p + 0xB3F4) = 0;
    W(p + 0xB3A4) = 0;
    H(p + 0xB3E4) = 0;
    H(p + 0xB3E8) = 0xFFFF;
    B(p + 0xB350) = 0;
    B(p + 0xB351) = 0;
    B(p + 0xB352) = 0;
    B(p + 0xB353) = 0;
    B(p + 0xB358) = 0;
    H(p + 0xB354) = 0;
    H(p + 0xB370) = 0;
    F(p + 0xB374) = z;
    H(p + 0xB372) = 0;
    F(p + 0xB378) = z;
    F(p + 0xB368) = z;
    F(p + 0xB364) = z;
    F(p + 0xB3CC) = z;
    W(p + 0xB3A0) = 0;
    for (uint8_t i = 0; i <= 3; i++)
        W(p + 0xB3AC + i * 4) = 0;
    B(p + 0xB3C0) = 0;
    W(p + 0xB3BC) = 0;
    W(p + 0xB3E0) &= ~0x800000u;
    func_8007B9F8(W(MGR + 0x2D894), p + 0xB35C);
    func_8007B9F8(W(MGR + 0x2D894), p + 0x49C);
    W(p + 0xB38C) = 1;
    F(p + 0x494) = F(0x800F4320u);
}
}
