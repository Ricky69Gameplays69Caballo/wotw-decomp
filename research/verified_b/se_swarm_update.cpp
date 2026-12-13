// Swarm special event update (0x800713C0). After func_80071E5C moves the leader trail, steps the 75 swarm members
// (three groups of 25 at +0x194, 0x2C bytes each: position, velocity, formation offset, speed limit, trail slot byte,
// state byte). A following member (state 1) steers towards its trail point (+0x44 ring of 20, offset by the trail
// head +0x134), damping and jittering its velocity, clamps its speed and moves; while the swarm attacks (+0xF54 == 3)
// one that reaches the target player (+0x138) bounces off at random (state 2) and the first such hit is recorded
// (+4, position +0x13C). A bouncing member falls under gravity until it drops below the floor or the swarm leaves
// (+0xF54 == 4); idle members join in order while the swarm gathers (+0xF54 == 1). Ends with func_8007195C.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F6000u + (off))

extern "C" {
void func_80071E5C(uint8_t *self);
void func_8007195C(uint8_t *self);
float func_800037C0(float *v);                                         // vector length
float func_80004B70(void);                                             // random 0..1
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline float fmsubs(float a, float b, float c) {
    float r;
    __asm__("fmsubs %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline void damp(uint8_t *v, float step) {
    float c = K(0x33C);
    float x = F(v);
    if (x > c)
        F(v) = x - step;
    else if (x < c)
        F(v) = x + step;
}

extern "C" void func_800713C0(uint8_t *self) {
    func_80071E5C(self);
    float pull = K(0x338), step = K(0x340), half = K(0x348);
    float spread = K(0x358), centre = K(0x35C), drag = K(0x364);
    uint32_t n = 0;
    for (uint8_t g = 1;; g++) {
        for (uint8_t j = 0; j <= 0x18; j++, n++) {
            uint8_t *e = self + 0x194 + n * 0x2C;
            uint8_t st = B(e + 0x29);
            if (st == 1) {
                uint8_t slot = (int)(B(e + 0x28) + B(self + 0x134)) % 20;
                uint8_t *t = self + 0x44 + slot * 0xC;
                float d[3];
                float ox = F(e + 0) - F(e + 0x18);
                *(volatile uint32_t *)&d[0] = W(t + 0);
                *(volatile uint32_t *)&d[1] = W(t + 4);
                *(volatile uint32_t *)&d[2] = W(t + 8);
                d[0] = d[0] - ox;
                *(volatile float *)&d[0] = d[0];
                d[1] = d[1] - (F(e + 4) - F(e + 0x1C));
                *(volatile float *)&d[1] = d[1];
                d[2] = d[2] - (F(e + 8) - F(e + 0x20));
                *(volatile float *)&d[2] = d[2];
                float dist = func_800037C0(d) / K(0x32C);
                float cap = K(0x330);
                float speed = dist * cap / K(0x334);
                if (speed > cap)
                    speed = cap;
                float lim = F(e + 0x24);
                if (dist > lim) {
                    d[0] = d[0] / dist;
                    d[1] = d[1] / dist;
                    d[2] = d[2] / dist;
                } else {
                    d[0] = d[0] / lim;
                    d[2] = d[2] / lim;
                    d[1] = d[1] / lim;
                }
                F(e + 0xC) = F(e + 0xC) + d[0];
                F(e + 0x10) = F(e + 0x10) + d[1];
                F(e + 0x14) = F(e + 0x14) + d[2];
                float jit;
                if (dist > F(e + 0x24)) {
                    jit = speed * pull * speed;
                } else {
                    damp(e + 0xC, step);
                    damp(e + 0x10, step);
                    damp(e + 0x14, step);
                    jit = speed * pull * speed * K(0x344);
                }
                F(e + 0xC) = fmadds(func_80004B70() - half, jit, F(e + 0xC));
                F(e + 0x10) = fmadds(func_80004B70() - half, jit, F(e + 0x10));
                F(e + 0x14) = fmadds(func_80004B70() - half, jit, F(e + 0x14));
                float over = func_800037C0((float *)(e + 0xC)) / speed;
                if (over > K(0x34C)) {
                    F(e + 0xC) = F(e + 0xC) / over;
                    F(e + 0x10) = F(e + 0x10) / over;
                    F(e + 0x14) = F(e + 0x14) / over;
                }
                F(e + 0) = F(e + 0) + F(e + 0xC);
                F(e + 4) = F(e + 4) + F(e + 0x10);
                float z = F(e + 8) + F(e + 0x14);
                F(e + 8) = z;
                if (B(self + 0xF54) != 3)
                    continue;
                uint32_t pl = MGR + B(self + 0x138) * 0xB400 + 0xB4EC;
                float hit = K(0x350);
                float dx = F(e + 0) - F(pl + 8);
                *(volatile float *)&d[0] = dx;
                float dy = F(e + 4) - F(pl + 0xC);
                *(volatile float *)&d[1] = dy;
                float dz = z - F(pl + 0x10);
                float dsq = fmadds(dz, dz, fmadds(dx, dx, dy * dy));
                *(volatile float *)&d[2] = dz;
                if (!(dsq < hit))
                    continue;
                F(e + 0xC) = -F(e + 0xC);
                F(e + 0x10) = -F(e + 0x10);
                F(e + 0x14) = -F(e + 0x14);
                F(e + 0xC) = fmsubs(func_80004B70(), spread, centre);
                float r = func_80004B70();
                F(e + 0x10) = r + r;
                F(e + 0x14) = fmsubs(func_80004B70(), spread, centre);
                B(e + 0x29) = 2;
                if (W(self + 4) == 0) {
                    W(self + 4) = 1;
                    W(self + 0x13C) = W(e + 0);
                    W(self + 0x140) = W(e + 4);
                    W(self + 0x144) = W(e + 8);
                }
            } else if (st == 2) {
                if (B(self + 0xF54) == 4) {
                    B(e + 0x29) = 1;
                    continue;
                }
                float vy = F(e + 0x10) - K(0x360);
                F(e + 0x10) = vy;
                if (vy < K(0x354)) {
                    B(e + 0x29) = 1;
                    continue;
                }
                float vx = F(e + 0xC), vz = F(e + 0x14);
                F(e + 0) = F(e + 0) + vx;
                F(e + 0xC) = vx * drag;
                F(e + 8) = F(e + 8) + vz;
                F(e + 4) = F(e + 4) + F(e + 0x10);
                F(e + 0x14) = vz * drag;
            } else if (B(self + 0xF54) == 1 && W(self + 4) > n) {
                B(e + 0x29) = 1;
            }
        }
        if (g > 2)
            break;
    }
    func_8007195C(self);
}
