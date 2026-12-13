// Swarm special event bird flock (0x8007195C), five birds at +0xE78 (0x2C each: position, velocity, spawn direction,
// timer byte +0x28, state byte +0x29). When a bird's timer runs out: a flying bird (state 1) respawns beside the
// camera (on a random side of its view direction) heading across the view for 180..250 ticks, or turns to leave
// (state 3, 200 ticks) once the swarm leaves; a circling bird (state 2) restarts from its perch with a small random
// drift. Otherwise the bird moves: flying birds wobble vertically, leaving birds climb away, and circling birds
// wander inside their box, again turning to leave when the swarm does.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F6000u + (off))

extern "C" {
void func_800038C0(float *out, float *a, float *b);                    // cross product
void func_800037F8(float *v);                                          // normalise
uint32_t func_80004C18(uint32_t lo, uint32_t hi);                       // random in range
float func_80004B70(void);                                             // random 0..1
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" void func_8007195C(uint8_t *self) {
    float zero = K(0x368), ahead = K(0x378), across = K(0x370), perch_y = K(0x374);
    float centre = K(0x384), drift = K(0x388), wobble = K(0x38C), push = K(0x390), wander = K(0x394);
    float fwd[3], up[3], side[3];
    for (uint8_t k = 0; k != 5; k++) {
        uint8_t *q = self + k * 0x2C;
        uint8_t t = B(q + 0xEA0) - 1;
        B(q + 0xEA0) = t;
        if (t == 0) {
            uint8_t st = B(q + 0xEA1);
            if (st == 2) {
                F(q + 0xE78) = K(0x37C);
                F(q + 0xE7C) = perch_y;
                F(q + 0xE80) = K(0x380);
                F(q + 0xE84) = (func_80004B70() - centre) * drift;
                F(q + 0xE88) = (func_80004B70() - centre) * drift;
                F(q + 0xE8C) = (func_80004B70() - centre) * drift;
            } else if (st == 1) {
                if (B(self + 0xF54) == 4) {
                    B(q + 0xEA0) = 0xC8;
                    B(q + 0xEA1) = 3;
                    continue;
                }
                uint32_t cam = MGR + 0x2D878;
                *(volatile float *)&fwd[0] = F(W(cam) + 0x2F8) - F(W(cam) + 0x2EC);
                *(volatile float *)&fwd[1] = F(W(cam) + 0x2FC) - F(W(cam) + 0x2F0);
                *(volatile float *)&up[1] = K(0x36C);
                *(volatile float *)&up[0] = zero;
                *(volatile float *)&fwd[2] = F(W(cam) + 0x300) - F(W(cam) + 0x2F4);
                *(volatile float *)&up[2] = zero;
                func_800038C0(side, up, fwd);
                func_800037F8(side);
                func_800037F8(fwd);
                float dir = func_80004C18(0, 1) == 0 ? K(0x370) : K(0x374);
                F(q + 0xE90) = fmadds(*(volatile float *)&side[0], dir, *(volatile float *)&fwd[0] * ahead);
                F(q + 0xE94) = fmadds(*(volatile float *)&side[1], dir, *(volatile float *)&fwd[1] * ahead);
                F(q + 0xE98) = fmadds(*(volatile float *)&side[2], dir, *(volatile float *)&fwd[2] * ahead);
                F(q + 0xE78) = F(W(cam) + 0x2F8) + F(q + 0xE90);
                F(q + 0xE7C) = F(W(cam) + 0x2FC) + F(q + 0xE94);
                F(q + 0xE80) = F(W(cam) + 0x300) + F(q + 0xE98);
                dir = dir * (func_80004B70() + K(0x36C));
                F(q + 0xE84) = *(volatile float *)&side[0] * dir / across;
                F(q + 0xE88) = *(volatile float *)&side[1] * dir / across;
                F(q + 0xE8C) = *(volatile float *)&side[2] * dir / across;
                B(self + k * 0x2C + 0xEA0) = func_80004C18(0xB4, 0xFA);
            }
            continue;
        }
        F(q + 0xE78) = F(q + 0xE78) + F(q + 0xE84);
        F(q + 0xE7C) = F(q + 0xE7C) + F(q + 0xE88);
        F(q + 0xE80) = F(q + 0xE80) + F(q + 0xE8C);
        uint8_t st = B(q + 0xEA1);
        if (st == 1) {
            F(q + 0xE88) = fmadds(func_80004B70() - centre, wobble, F(q + 0xE88));
        } else if (st == 3) {
            F(q + 0xE84) = fmadds(func_80004B70(), push, F(q + 0xE84));
            F(q + 0xE8C) = fmadds(func_80004B70(), push, F(q + 0xE8C));
            F(q + 0xE88) = F(q + 0xE88) + wobble;
            func_800037F8((float *)(q + 0xE84));
        } else if (st == 2) {
            if (B(self + 0xF54) == 4) {
                B(q + 0xEA0) = 0xC8;
                B(q + 0xEA1) = 3;
                continue;
            }
            F(q + 0xE84) = fmadds(func_80004B70(), wander, F(q + 0xE84));
            F(q + 0xE88) = fmadds(func_80004B70(), wander, F(q + 0xE88));
            F(q + 0xE8C) = fmadds(func_80004B70(), wander, F(q + 0xE8C));
            float lo = K(0x398), hi = K(0x39C);
            if (F(q + 0xE78) < lo)
                F(q + 0xE84) = F(q + 0xE84) + push;
            if (F(q + 0xE78) > hi)
                F(q + 0xE84) = F(q + 0xE84) - push;
            if (F(q + 0xE7C) < K(0x3A0))
                F(q + 0xE88) = F(q + 0xE88) + push;
            if (F(q + 0xE7C) > perch_y)
                F(q + 0xE88) = F(q + 0xE88) - push;
            if (F(q + 0xE80) < lo)
                F(q + 0xE8C) = F(q + 0xE8C) + push;
            if (F(q + 0xE80) > hi)
                F(q + 0xE8C) = F(q + 0xE8C) - push;
            func_800037F8((float *)(q + 0xE84));
            B(q + 0xEA0) = B(q + 0xEA0) + 1;
        }
    }
}
