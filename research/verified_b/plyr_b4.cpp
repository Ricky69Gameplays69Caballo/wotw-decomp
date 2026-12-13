// CPlayer::UpdatePowerups (0x800425A4: powerup countdown, shield effect timer and the shield hand-over to whoever
// broke it) and CPlayer::DetermineGravity (0x800431A0: per-animation gravity scaling, the level-6 ceiling clamp and
// the default camera-relative gravity from 0x8002C174).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_800433A4(uint8_t *self);
void func_80047590(uint32_t fx, int a, float f);
int func_800457D0(uint32_t combat, uint8_t *who);
void func_80043434(uint32_t player, float t, int kind);
void func_8002C174(uint32_t camera, uint32_t gravity);
void func_80082874(void *dst, int c, uint32_t n);      // memset

static inline float frame_rate(void) {
    union {
        uint64_t u;
        double d;
    } fps;
    fps.u = 0x4330000000000000ull | W(0x800FC960u);
    return (float)(fps.d - *(volatile double *)0x800F4698u);
}

// CPlayer::UpdatePowerups
void func_800425A4(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    float dt = F(0x800F46A0u) / frame_rate();
    if (B(p + 0xB36C) != 0x63) {
        float t = F(p + 0xB364) - dt;
        F(p + 0xB364) = t;
        if (t <= F(0x800F46A4u))
            func_800433A4(self);
    }
    if (B(p + 0xB36C) != 2)
        return;
    func_80047590(p + 0x87BC, 1, F(0x800F46A8u) / frame_rate());
    float t2 = F(p + 0xB368);
    if (t2 > F(0x800F46A4u)) {
        F(p + 0xB368) = t2 - dt;
        return;
    }
    uint8_t who = 0x42;
    int give = 0, hit = 0;
    if (W(p + 0xAFF8) & 4)
        hit = 1;
    if (func_800457D0(p + 0x8770, &who) != 0) {
        hit = 1;
        give = 1;
    } else {
        uint32_t o = W(p + 0xB394);
        if (o != 0 && (W(o + 0xB3E0) & 0x400000))
            hit = 1;
    }
    if (W(p + 0xB3E0) & 4) {
        uint32_t o = W(p + 0xB3A0);
        if (o != 0) {
            hit = 1;
            who = B(o + 0xB385);
            give = 1;
        }
    }
    if (W(p + 0xB3E0) & 0x400000)
        hit = 1;
    if (hit == 0)
        return;
    uint32_t o = W(p + 0xB394);
    if (o == 0)
        return;
    if (W(o + 0x87D8) != 0)
        return;
    float t = F(p + 0xB364);
    func_800433A4(self);
    if (give != 0) {
        func_80043434(MGR + 0x520 + who * 0xB400u, t, 2);
    } else {
        o = W(p + 0xB394);
        if (o != 0)
            func_80043434(o, t, 2);
    }
}

// CPlayer::DetermineGravity
void func_800431A0(uint8_t *self) {
    uint32_t p = (uint32_t)self;
    if (B(p + 0xB383) == 9 && W(p + 0x87D8) != 0) {
        F(p + 0xB310) = F(0x800F4704u);
        return;
    }
    if (W(p + 0xB3E0) & 0x10) {
        F(p + 0xB310) = F(0x800F4704u);
        return;
    }
    uint8_t a = B(p + 0x8740);
    if (a == 0x1D || a == 0x27) {
        float k = F(p + 0x8728) <= F(0x800F470Cu) ? F(0x800F4710u) : F(0x800F4714u);
        F(p + 0xB310) = F(p + 0xB310) * k;
        func_8002C174(W(MGR + 0x2D87C), p + 0xB30C);
        return;
    }
    if (a == 0x1C || a == 0x12) {
        F(p + 0xB310) = F(p + 0xB310) * F(0x800F4708u);
        func_8002C174(W(MGR + 0x2D87C), p + 0xB30C);
        return;
    }
    if (B(W(MGR + 0x518) + 0x5BD) == 6 && (uint8_t)(a - 0x38) <= 1) {
        float tab[11];
        func_80082874(tab, 0, 0x2C);
        float g = F(p + 0xB310) + F(0x800F4718u);
        F(p + 0xB310) = g;
        float lim = tab[B(p + 0xB383)] + F(0x800F471Cu) + F(W(MGR + 0x2D880) + 0x4664);
        float h = F(p + 0xAFD8);
        if (h + g > lim)
            F(p + 0xB310) = lim - h;
        return;
    }
    func_8002C174(W(MGR + 0x2D87C), p + 0xB30C);
}
}
