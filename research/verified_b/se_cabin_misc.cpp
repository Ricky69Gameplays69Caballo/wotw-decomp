// Special events: particle update (0x8006B0E0, four sets of five particles of 0xCC bytes: position += velocity,
// gravity on the vertical speed, spin, lifetime countdown), spawn point choice (0x8006CD1C, two items on two
// different random spawn points of the arena's point table W(MGR+0x4F4)) and event reset (0x8006CE24).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define TICKS_PER_SEC W(0x800FC960u)
#define K(off) F(0x800F5000u + (off))

extern "C" {
int func_80004C18(int lo, int hi);                                     // DUN_RandomNumber
void func_80079E4C(uint8_t *item, uint32_t point);
void func_8007A30C(uint8_t *item, int a, uint8_t *b, uint8_t *c, uint8_t *d);
uint32_t func_80029FF0(void);                                          // game time
void func_8006CC64(uint8_t *self);
void func_8007B9F8(uint32_t bank, uint8_t *handles);
}

extern "C" void func_8006B0E0(uint8_t *self) {
    float gravity = K(0xE40);
    for (uint8_t s = 0; s <= 3; s++) {
        for (uint8_t k = 0; k <= 4; k++) {
            uint8_t *p = self + s * 0x3FC + k * 0xCC;
            if (W(p + 0xCD8) == 0)
                continue;
            F(p + 0xC18) = F(p + 0xC18) + F(p + 0xC24);
            F(p + 0xC1C) = F(p + 0xC1C) + F(p + 0xC28);
            F(p + 0xC20) = F(p + 0xC20) + F(p + 0xC2C);
            F(p + 0xC28) = F(p + 0xC28) - gravity;
            F(p + 0xC30) = F(p + 0xC30) + F(p + 0xCE0);
            F(p + 0xC38) = F(p + 0xC38) + F(p + 0xCE0);
            uint8_t life = B(p + 0xCDC) - 1;
            B(p + 0xCDC) = life;
            if (life == 0)
                W(p + 0xCD8) = 0;
        }
    }
}

extern "C" void func_8006CD1C(uint8_t *self) {
    uint8_t first = 0;
    uint8_t k = 0;
    do {
        uint8_t *item = self + 0xEC + k * 0xB68;
        B(item + 0xB5C) = 0;
        B(item + 0xB5E) = 0;
        B(item + 0xB5D) = 0;
        W(item + 0xB58) = W(self + 0xC8) + func_80004C18(TICKS_PER_SEC * 2, TICKS_PER_SEC * 5);
        uint8_t point;
        if (k == 0) {
            point = func_80004C18(0, 3);
            first = point;
            k = 1;
        } else {
            k++;
            do
                point = func_80004C18(0, 3);
            while (point == first);
        }
        func_80079E4C(item, W(MGR + 0x4F4) + point * 0x2D4);
        func_8007A30C(item, 0, item + 0xB54, item + 0xB3C, item + 0xB48);
    } while (k != 2);
}

extern "C" void func_8006CE24(uint8_t *self) {
    W(self + 0xC4) = 0;
    W(self + 0xE4) = 0;
    uint32_t now = func_80029FF0();
    W(self + 0xC8) = now + func_80004C18(TICKS_PER_SEC * 0x1E, TICKS_PER_SEC * 0x2D);
    B(self + 0xD6) = 0;
    B(self + 0xD5) = 1;
    W(self + 0xCC) = W(self + 0xC8) + func_80004C18(TICKS_PER_SEC * 2, TICKS_PER_SEC * 5);
    func_8006CD1C(self);
    func_8006CC64(self);
    uint32_t a = W(MGR + 0x4F8);
    float lo = F(0x800F6038u), hi = F(0x800F603Cu);
    F(self + 0xA8) = F(a) - lo;
    F(self + 0xAC) = F(a + 4) + hi;
    F(self + 0xB0) = F(a + 8);
    F(self + 0xB4) = F(a + 0xC);
    F(self + 0xB8) = F(a + 0x10) + hi;
    B(self + 0xC1) = 0xC7;
    B(self + 0xC0) = 0xC7;
    F(self + 0xBC) = F(a + 0x14) - lo;
    W(self + 0xD8) = 0;
    func_8007B9F8(W(MGR + 0x2D894), self + 0xDC);
}
