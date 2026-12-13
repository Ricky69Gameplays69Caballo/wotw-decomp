// Special event items: stop (0x8006CF6C: both items to state 2, camera effects and the looping sound released)
// and touch test (0x8006D044: an object touching an active item (state 1) that it has not touched recently gets it
// via func_8006C540 with a random variant, and is blocked from that item for two seconds).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define TICKS_PER_SEC W(0x800FC960u)
#define NONE 0xC7

extern "C" {
void func_8002B37C(uint32_t camera, int effect);
void func_8007B9D4(uint32_t bank, uint8_t *handles);
int func_80004C18(int lo, int hi);                                     // DUN_RandomNumber
void func_8006C540(int item, int variant);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" void func_8006CF6C(uint8_t *self) {
    W(self + 0xE4) = 1;
    for (uint8_t k = 0; k != 2; k++)
        B(self + k * 0xB68 + 0xC48) = 2;
    for (int k = 0; k < 2; k++) {
        uint8_t effect = B(self + 0xC0 + k);
        if (effect != NONE) {
            func_8002B37C(W(MGR + 0x2D878), effect);
            B(self + 0xC0 + k) = NONE;
        }
    }
    if (W(self + 0xD8) != 0) {
        W(self + 0xD8) = 0;
        func_8007B9D4(W(MGR + 0x2D894), self + 0xDC);
    }
}

extern "C" int func_8006D044(uint8_t *self, uint8_t *obj) {
    float margin = F(0x800F6040u);
    int got = 0;
    for (uint8_t k = 0; k != 2; k++) {
        uint8_t *item = self + 0xEC + k * 0xB68;
        if (B(item + 0xB5C) != 1)
            continue;
        uint8_t *block = item + 0xB5D;
        if (block[B(obj) - 1] != 0)
            continue;
        volatile float d[3];
        float dy = F(obj + 0xC) - F(item + 0xB40);
        float dx = F(obj + 8) - F(item + 0xB3C);
        float dz = F(obj + 0x10) - F(item + 0xB44);
        float d2 = fmadds(dz, dz, fmadds(dx, dx, dy * dy));
        d[0] = dx;
        d[1] = dy;
        d[2] = dz;
        float r = F(obj + 4) + margin;
        if (d2 < r * r) {
            int variant = func_80004C18(1, 0);
            got = 1;
            func_8006C540(k, (uint8_t)variant);
            *(volatile uint8_t *)&block[B(obj) - 1] = TICKS_PER_SEC * 2;
        }
    }
    return got;
}
