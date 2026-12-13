// SpecialEvents/SE_Market: event tick (0x80070FF0, func_80070FF0). Runs the shutter state (0x80070B64), then the event
// phase machine at this+0xF54: 0 wait for the random start time (this+8) -> 1 announce (two CreateEffect 0x1E, spawn the
// two vendors, start the music), 1 -> 2 after 150 ticks, 2 -> 4 after 15 s, 3 sale running (player reward at tick 50,
// end at 100), 4 cleanup after 260 ticks (remove vendors, stop music, schedule the next event in 20..30 s).
#include <stdint.h>
extern "C" {

int func_80004C18(int lo, int hi);                                      // DUN_RandomNumber
void func_8007B7F4(uint8_t *snd, uint32_t bank, uint32_t id);
void func_8007C274(uint8_t *handle, uint8_t *snd);
void func_8007C2F0(uint8_t *snd);
void func_8007B9D4(uint32_t bank, uint8_t *handle);
void func_80070B64(uint8_t *self);                                      // shutter / lighting state
void func_800713C0(uint8_t *self);                                      // per-frame vendor update
void func_8007087C(uint8_t *self);                                      // reset the stalls
void func_80043964(uint8_t *player, uint8_t *prize);                    // give the player the sale item
int func_8002B2E8(uint8_t *camera, uint8_t *pos, uint8_t *target, uint32_t a, uint32_t b);   // add a camera focus point
void func_8002B37C(uint8_t *camera, uint32_t id);                       // remove it
void func_8004DFCC(uint8_t *sfx, uint32_t type, float *pos, float scale, uint32_t player, uint8_t *mat, uint32_t alt, void *data);

#define MGR (*(uint8_t **)0x801A5B44u)
#define B(p, o) (*(uint8_t *)((uint8_t *)(p) + (o)))
#define W(p, o) (*(uint32_t *)((uint8_t *)(p) + (o)))
#define F(p, o) (*(float *)((uint8_t *)(p) + (o)))
#define SFX ((uint8_t *)W(MGR + 0x30000, -0x2778))
#define CAM ((uint8_t *)W(MGR + 0x30000, -0x2788))
#define BANK W(MGR + 0x30000, -0x276C)
#define ONE (*(const float *)0x800F6328u)
#define TICKS_PER_SEC (*(const uint32_t *)0x800FC960u)

static inline void sale_over(uint8_t *self, uint8_t *snd) {
    B(self, 0xF54) = 4;
    W(self, 4) = 0;
    F(self, 0x14) = ONE;
    func_8007B7F4(snd, BANK, 3);
    func_8007C2F0(snd);
}

void func_80070FF0(uint8_t *self) {
    uint8_t snd[0x20];
    int32_t t;
    if (W(self, 0xC)) {
        func_8004DFCC(SFX, 0x2F, 0, ONE, 0, 0, 0, 0);
        W(self, 0xC) = 0;
    }
    if (W(MGR + 0x30000, -0x2764)) W(self, 4) = 0;
    func_80070B64(self);
    switch (B(self, 0xF54)) {
    case 1:
        t = W(self, 4) + 1;
        W(self, 4) = t;
        if (t == 0x96) {
            B(self, 0xF54) = 2;
            W(self, 4) = 0;
        }
        break;
    case 2:
        t = W(self, 4) + 1;
        W(self, 4) = t;
        if (t == (int32_t)(TICKS_PER_SEC * 15)) sale_over(self, snd);
        break;
    case 3:
        if (W(self, 4) == 0) break;
        t = W(self, 4) + 1;
        W(self, 4) = t;
        if (t == 0x64) sale_over(self, snd);
        else if (t == 0x32) func_80043964(MGR + B(self, 0x138) * 0xB400 + 0x520, self + 0x13C);
        break;
    case 4:
        t = W(self, 4) + 1;
        W(self, 4) = t;
        if (t != 0x104) break;
        B(self, 0xF54) = 0;
        func_8007087C(self);
        if (B(self, 0x160) != 0xC7) {
            func_8002B37C(CAM, B(self, 0x160));
            B(self, 0x160) = 0xC7;
        }
        if (B(self, 0x161) != 0xC7) {
            func_8002B37C(CAM, B(self, 0x161));
            B(self, 0x161) = 0xC7;
        }
        W(self, 4) = 0;
        t = func_80004C18(TICKS_PER_SEC * 20, TICKS_PER_SEC * 30);
        W(self, 0x164) = 0;
        W(self, 8) = t;
        func_8007B9D4(BANK, self + 0x174);
        return;
    case 0:
        if (W(self, 0x10)) return;
        t = W(self, 4) + 1;
        W(self, 4) = t;
        if (t != (int32_t)W(self, 8)) return;
        B(self, 0xF54) = 1;
        W(self, 4) = 0;
        F(self, 0x14) = ONE;
        func_8004DFCC(SFX, 0x1E, 0, ONE, 0, 0, 0, 0);
        func_8004DFCC(SFX, 0x1E, 0, ONE, 0, 0, 1, 0);
        if (B(self, 0x160) == 0xC7) B(self, 0x160) = func_8002B2E8(CAM, self + 0x148, self + 0x148, 1, 0);
        if (B(self, 0x161) == 0xC7) B(self, 0x161) = func_8002B2E8(CAM, self + 0x154, self + 0x154, 1, 0);
        W(self, 0x164) = 1;
        func_8007B7F4(snd, BANK, 2);
        func_8007C274(self + 0x174, snd);
        func_8007C2F0(snd);
        return;
    default:
        return;
    }
    func_800713C0(self);
}
}
