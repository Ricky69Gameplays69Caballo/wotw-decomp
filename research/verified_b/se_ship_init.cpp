// Ship special event start (0x800745A0). Resets the three sails (scales, mesh animation range from func_800AF42C /
// func_800AF400, flags), the hit flag, a random 30..45 second countdown, the two cannon positions (the arena spawn
// block raised by a fixed height), both camera effects and the players' hold flags, rewinds the animation list to
// each record's start frame, lowers every sail (func_80074404) and plays the two cannon sounds.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define TICKS_PER_SEC W(0x800FC960u)
#define K(off) F(0x800F6000u + (off))
#define NONE 0xC7

extern "C" {
uint16_t func_800AF42C(uint8_t *mesh, int a);
uint16_t func_800AF400(uint8_t *mesh, uint16_t a);
uint32_t func_80004C18(uint32_t lo, uint32_t hi);                       // random in range
void func_80074404(uint8_t *self, int lifted_only);
void func_8004DFCC(uint32_t sfx, int id, void *pos, int a, int b, int c, int d, int e, float vol);
}

extern "C" void func_800745A0(uint8_t *self) {
    uint32_t pos[2][4];
    float one = K(0x638);
    for (uint8_t i = 0; i != 3; i++) {
        uint32_t o = i * 0x309C;
        F(self + 0x3094 + o) = one;
        F(self + 0x2060 + o) = one;
        H(self + o + 0x2064) = 0;
        H(self + o + 0x2066) = 1;
        uint16_t r = func_800AF42C(self + o + 4, 1);
        H(self + o + 0x2068) = r;
        H(self + o + 0x3092) = func_800AF400(self + o + 4, r);
        B(self + o + 0x3098) = 1;
        B(self + o + 0x3090) = 0;
        W(self + 0x309C + o) = 0;
    }
    B(self + 0x93AC) = 0;
    uint32_t t = TICKS_PER_SEC;
    W(self + 0x91D8) = func_80004C18(t * 0x1E, t * 0x2D);
    float up = K(0x63C);
    uint32_t m = W(MGR + 0x4F8);
    F(self + 0x935C) = F(m + 0);
    F(self + 0x9360) = F(m + 4) + up;
    F(self + 0x9364) = F(m + 8);
    F(self + 0x9368) = F(m + 0xC);
    F(self + 0x936C) = F(m + 0x10) + up;
    F(self + 0x9370) = F(m + 0x14);
    B(self + 0x9375) = NONE;
    B(self + 0x9374) = NONE;
    for (uint8_t p = 0; p != 4; p++)
        B(self + 0x9376 + p) = 0;
    uint32_t rec = W(self + 0x9390);
    for (uint8_t k = 0; (int)k != (int)W(self + 0x9384); k++, rec += 0x20) {
        W(self + 0x9394 + k * 4) = W(rec + 4);
        B(self + 0x93A0 + k) = 0;
    }
    func_80074404(self, 0);
    for (int j = 0; j < 3; j++) {
        pos[0][j] = W(0x800F6620u + j * 4);
        pos[1][j] = W(0x800F662Cu + j * 4);
    }
    func_8004DFCC(W(MGR + 0x2D888), 0x31, pos[0], 0, 0, 0, 0, 0, K(0x640));
    func_8004DFCC(W(MGR + 0x2D888), 0x31, pos[1], 0, 0, 0, 0, 0, K(0x640));
}
