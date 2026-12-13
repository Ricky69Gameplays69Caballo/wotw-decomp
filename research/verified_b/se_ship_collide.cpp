// Ship special event player collision callback (0x80074920). While the cannons are armed (+0x93AC 2 or 3) the
// eight blast zones (+0x91DC, 0x30 apart; func_80074E1C tests a point) work as walls in three waves by countdown
// (+0x91D8): a player about to step into an active zone has his horizontal motion stopped. Each wave also fires for
// a few ticks (0x37.., 0x7D.., 0xC8..): a player standing in one of its zones while the cannons are live (state 2)
// and not already hit is knocked down (func_80043A90) and marked hit for 90 ticks. Always returns 0.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F6000u + (off))

extern "C" {
int func_80074E1C(uint8_t *self, uint8_t *zone, float *point);
void func_80043A90(uint32_t player, int a, int b, float k);
}

#define ZONE(z) (self + 0x91DC + (z) * 0x30)

// Zones lo..hi block the step from pos to next (entering one); true as soon as one does.
static int blocks(uint8_t *self, int lo, int hi, float *pos, float *next) {
    for (int z = lo; z <= hi; z++)
        if (func_80074E1C(self, ZONE(z), pos) == 0 && func_80074E1C(self, ZONE(z), next) != 0)
            return 1;
    return 0;
}

static int inside(uint8_t *self, int lo, int hi, float *pos, int hit) {
    for (int z = lo; z <= hi; z++) {
        int h = func_80074E1C(self, ZONE(z), pos);
        hit = (hit != 0) | (h != 0);
    }
    return hit;
}

extern "C" int func_80074920(uint8_t *self, uint8_t *rec, float *vel) {
    uint8_t p = B(rec) - 1;
    uint8_t st = B(self + 0x93AC);
    if ((uint32_t)(st - 2) > 1)
        return 0;
    float *pos = (float *)(rec + 8);
    float next[3];
    *(volatile uint32_t *)&next[0] = W(rec + 8);
    *(volatile uint32_t *)&next[1] = W(rec + 0xC);
    *(volatile uint32_t *)&next[2] = W(rec + 0x10);
    next[0] = next[0] + vel[0];
    next[1] = next[1] + vel[1];
    next[2] = next[2] + vel[2];
    uint32_t t = W(self + 0x91D8);
    int stop = 0;
    if (t > 0x3C || (st == 3 && t <= 0x45))
        stop = blocks(self, 0, 1, pos, next);
    if (!stop) {
        t = W(self + 0x91D8);
        if (t > 0x82 || (B(self + 0x93AC) == 3 && t <= 0x45))
            stop = blocks(self, 2, 4, pos, next);
    }
    if (!stop) {
        t = W(self + 0x91D8);
        if (t > 0xCD || (B(self + 0x93AC) == 3 && t <= 0x45))
            stop = blocks(self, 5, 7, pos, next);
    }
    if (stop) {
        float zero = K(0x644);
        vel[2] = zero;
        vel[0] = zero;
    }
    if (B(self + 0x93AC) != 2 || B(self + 0x9376 + p) != 0)
        return 0;
    int hit = 0;
    if (W(self + 0x91D8) - 0x37 <= 4)
        hit = inside(self, 0, 1, pos, 0);
    if (W(self + 0x91D8) - 0x7D <= 4)
        hit = inside(self, 2, 4, pos, hit);
    if (W(self + 0x91D8) - 0xC8 <= 4)
        hit = inside(self, 5, 7, pos, hit);
    if (hit) {
        func_80043A90(MGR + p * 0xB400 + 0x520, 1, 0, K(0x648));
        B(self + 0x9376 + p) = 1;
        B(self + 0x937A + p) = 0x5A;
    }
    return 0;
}
