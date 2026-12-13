// Cabin scenery object update (0x8006D150). Counts down the suits' per-player cooldowns, starts the storm at its
// scheduled time (+0xC8: thunder and the looping rain sound in +0xDC), then runs the cabin rock (+0xE8): it starts
// the two spray effects (0), swings the seven hanging props (0x10 apart from +0x34, axis byte +0x42, speed +0x40) up
// to their limits (1) until all six limited ones are full (2), and finally shakes them by a fixed table (3) for 64
// ticks before stopping the effects and the rain and finishing through its virtual call. The scheduled gust (+0xCC)
// sounds once. Each of the two diving suits drops in at its time (+0xB58), pops up with a damped wobble (scale
// +0xB60, phase +0xB64), steps its suit animation (state at 0x801A5E18) and, once the wearer has no cooldown left,
// is handed to him (func_8007A30C); with both suits taken the cabin settles (func_8006CC64).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define TICKS_PER_SEC W(0x800FC960u)
#define K(off) F(0x800F6000u + (off))
#define SUIT 0x801A5E18u
#define NONE 0xC7

extern "C" {
uint32_t func_80029FF0(void);                                          // current tick
void func_8007B7F4(void *sound, uint32_t bank, int id);
void func_8007C274(uint8_t *slot, void *sound);
void func_8007C2F0(void *sound);
void func_8007B9D4(uint32_t bank, uint8_t *slot);
uint8_t func_8002B2E8(uint32_t camera, uint8_t *a, uint8_t *b, int c, int d);
void func_8002B37C(uint32_t camera, int effect);
void func_8004DFCC(uint32_t sfx, int id, void *pos, int a, int b, int c, int d, int e, float vol);
float func_800814EC(float a);                                          // sinf
void func_8006C540(int suit, int a);
int func_8007A3D8(uint8_t *rec, uint8_t *a, uint8_t *pos, uint8_t *angles, float k);
void func_8007A30C(uint8_t *rec, int suit, uint8_t *a, uint8_t *pos, uint8_t *angles);
void func_8006CC64(uint8_t *self);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

// Adds the prop's speed to its swing angle on its axis.
static inline void swing(uint8_t *e) {
    uint8_t ax = B(e + 0x42);
    if (ax == 0)
        F(e + 0x34) = F(e + 0x34) + (float)(uint32_t)B(e + 0x40);
    else if (ax == 1)
        F(e + 0x38) = F(e + 0x38) + (float)(uint32_t)B(e + 0x40);
    else if (ax == 2)
        F(e + 0x3C) = F(e + 0x3C) + (float)(uint32_t)B(e + 0x40);
}

extern "C" void func_8006D150(uint8_t *self) {
    uint32_t snd[8];
    if (W(self + 0xE4) != 0)
        return;
    for (uint8_t i = 0; i != 2; i++)
        for (uint8_t k = 0; k != 2; k++) {
            uint8_t *c = self + i * 0xB68 + 0xC49 + k;
            if (B(c) != 0)
                B(c) = B(c) - 1;
        }
    uint32_t now = func_80029FF0();
    if (W(self + 0xC4) == 0) {
        if (now != W(self + 0xC8) || W(MGR + 0x2D89C) != 0)
            return;
        W(self + 0xC4) = 1;
        func_8007B7F4(snd, W(MGR + 0x2D894), 0x14);
        func_8007C2F0(snd);
        W(self + 0xD8) = 1;
        func_8007B7F4(snd, W(MGR + 0x2D894), 4);
        func_8007C274(self + 0xDC, snd);
        func_8007C2F0(snd);
    }
    switch (B(self + 0xE8)) {
    case 0:
        if (W(self + 0xC4) == 0)
            break;
        B(self + 0xE8) = 1;
        if (B(self + 0xC0) == NONE)
            B(self + 0xC0) = func_8002B2E8(W(MGR + 0x2D878), self + 0xA8, self + 0xA8, 1, 0);
        if (B(self + 0xC1) == NONE)
            B(self + 0xC1) = func_8002B2E8(W(MGR + 0x2D878), self + 0xB4, self + 0xB4, 1, 0);
        break;
    case 1: {
        uint8_t full = 0;
        for (uint8_t j = 0; j != 7; j++) {
            uint8_t *e = self + j * 0x10;
            uint8_t v = B(e + 0x40) + 1;
            B(e + 0x40) = v;
            uint8_t lim = B(0x801832E0u + j);
            if (v > lim) {
                B(e + 0x40) = lim;
                full++;
                if (full == 6)
                    B(self + 0xE8) = 2;
            }
            swing(e);
        }
        break;
    }
    case 2:
        for (uint8_t j = 0; j != 7; j++)
            swing(self + j * 0x10);
        break;
    case 3: {
        for (uint8_t j = 0; j != 7; j++) {
            uint8_t *e = self + j * 0x10;
            uint8_t ax = B(e + 0x42);
            if (ax == 0)
                F(e + 0x34) = (float)(int8_t)B(0x80183304u + B(self + 0xA4));
            else if (ax == 1)
                F(e + 0x38) = (float)(int8_t)B(0x80183304u + B(self + 0xA4));
            else if (ax == 2)
                F(e + 0x3C) = (float)(int8_t)B(0x80183304u + B(self + 0xA4));
        }
        uint8_t t = B(self + 0xA4) + 1;
        B(self + 0xA4) = t;
        if (t != 0x40)
            break;
        func_8002B37C(W(MGR + 0x2D878), B(self + 0xC0));
        func_8002B37C(W(MGR + 0x2D878), B(self + 0xC1));
        B(self + 0xC1) = NONE;
        B(self + 0xC0) = NONE;
        W(self + 0xD8) = 0;
        func_8007B9D4(W(MGR + 0x2D894), self + 0xDC);
        uint32_t vt = W(self);
        ((void (*)(uint8_t *))W(vt + 0x1C))(self + (int16_t)H(vt + 0x18));
        break;
    }
    }
    if (now == W(self + 0xCC)) {
        func_8007B7F4(snd, W(MGR + 0x2D894), 9);
        func_8007C2F0(snd);
        B(self + 0xD5) = 0;
    }
    float start = K(0x58), unit = K(0x64), wob_f = K(0x6C), wob_a = K(0x70), anim = K(0x74), base = K(0x5C);
    int all = 1;
    for (uint8_t i = 0; i != 2; i++) {
        uint8_t *rec = self + 0xEC + i * 0xB68;
        uint8_t s = B(rec + 0xB5C);
        if (s == 0) {
            all = 0;
            if (now != W(rec + 0xB58))
                continue;
            B(rec + 0xB5C) = 1;
            F(rec + 0xB60) = base;
            F(rec + 0xB64) = start;
            func_8004DFCC(W(MGR + 0x2D888), 0x19, 0, i, 0, 0, 0, 0, start);
            continue;
        }
        if (s != 1)
            continue;
        all = 0;
        float ph = F(rec + 0xB64);
        float rise = K(0x60);
        if (ph < rise) {
            float v = ph + ph;
            F(rec + 0xB60) = v;
            float lo = K(0x5C);
            if (v < lo)
                F(rec + 0xB60) = lo;
            uint32_t ts = TICKS_PER_SEC;
            F(rec + 0xB64) = F(rec + 0xB64) + unit / (float)ts;
        } else {
            float d = ph - rise;
            float span = K(0x68);
            if (d < span) {
                float amp = (span - d) * wob_a;
                float a = d + d;
                float sn = func_800814EC((a + a) * wob_f);
                uint32_t ts = TICKS_PER_SEC;
                float p2 = F(rec + 0xB64);
                F(rec + 0xB60) = fmadds(amp, sn, unit);
                F(rec + 0xB64) = p2 + unit / (float)ts;
            } else {
                F(rec + 0xB60) = unit;
            }
        }
        uint32_t ts = TICKS_PER_SEC;
        uint32_t st = SUIT + i * 0x2C54;
        float f = F(st + 0x2C40) + anim / (float)ts;
        F(st + 0x2C40) = f;
        int fr = (int)f;
        int len = (int16_t)H(st + 0x2C48 + B(st + 0x2C4E) * 2);
        int cur = fr % len;
        H(st + 0xB9C) = cur;
        H(st + 0xB9E) = ((uint16_t)cur + 1) % len;
        float g = F(st + 0x2C40);
        F(st + 0xB98) = g - (float)(int)g;
        if (g >= (float)(len - 1))
            func_8006C540(i, 2);
        int busy = 1;
        uint32_t t2 = TICKS_PER_SEC;
        if (B(rec + 0xB5D) < t2 && B(rec + 0xB5E) < t2)
            busy = func_8007A3D8(rec, rec + 0xB54, rec + 0xB3C, rec + 0xB48, K(0x60));
        if (busy == 0) {
            func_8007A30C(rec, i, rec + 0xB54, rec + 0xB3C, rec + 0xB48);
            B(rec + 0xB5C) = 2;
        }
    }
    if (all && B(self + 0xE8) != 3) {
        func_8006CC64(self);
        B(self + 0xE8) = 3;
    }
}
