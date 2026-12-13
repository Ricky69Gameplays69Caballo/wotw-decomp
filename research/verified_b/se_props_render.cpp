// Special event render (0x8006D9F8): places and draws the seven props (records of 0x10 bytes at +0x34: position,
// geometry index +0x41) with a rotation matrix built by func_800045B8 at the geometry's base scale, then the warning
// lights: while the event runs (+0xE4 clear) the light counter +0xD6 makes them blink for frames 0..10, 15..20 and
// 23..38; after 40 frames the lights go to state 1 and the next warning time +0xCC is set 3..8 seconds ahead.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define TICKS_PER_SEC W(0x800FC960u)

extern "C" {
void func_800045B8(float *mtx, float *pos, float scale);
void func_800B8B68(uint8_t *scene, uint32_t geometry);
uint32_t func_80029FF0(void);                                          // game time
int func_80004C18(int lo, int hi);                                     // DUN_RandomNumber
}

static inline uint32_t geo(uint8_t *self, uint32_t idx) {
    return W(self + 0xC) + idx * 0x9C;
}

extern "C" void func_8006D9F8(uint8_t *self) {
    struct {
        float m[10];
        float pos[3];
    } f;
    for (uint8_t k = 0; k != 7; k++) {
        uint8_t *e = self + k * 0x10;
        uint32_t g = geo(self, B(e + 0x41));
        for (int j = 0; j < 3; j++)
            *(volatile uint32_t *)&f.pos[j] = W(e + 0x34 + j * 4);
        func_800045B8(f.m, f.pos, F(W(g) + 0x2C));
        static const uint8_t dst[9] = {0x10, 0x14, 0x18, 0x20, 0x24, 0x28, 0x30, 0x34, 0x38};
        for (int j = 0; j < 9; j++)
            F(g + dst[j]) = ((volatile float *)f.m)[j];
        func_800B8B68(self + 4, g);
    }
    if (W(self + 0xE4) != 0)
        return;
    uint8_t s = B(self + 0xD5);
    int flash = 0;
    if (s == 0) {
        uint8_t c = B(self + 0xD6);
        uint8_t n = c + 1;
        B(self + 0xD6) = n;
        if (c <= 10)
            flash = 1;
        if ((uint8_t)(c - 0xF) <= 5)
            flash = 1;
        if ((uint8_t)(c - 0x17) <= 0xF)
            flash = 1;
        if (n > 0x28) {
            B(self + 0xD6) = s;
            B(self + 0xD5) = 1;
            uint32_t now = func_80029FF0();
            W(self + 0xCC) = now + func_80004C18(TICKS_PER_SEC * 3, TICKS_PER_SEC * 8);
        }
    } else if (s == 1) {
        B(self + 0xD6) = 0;
    }
    if (flash) {
        func_800B8B68(self + 4, geo(self, B(self + 0xD4)));
        func_800B8B68(self + 4, geo(self, B(self + 0xD1)));
        func_800B8B68(self + 4, geo(self, B(self + 0xD3)));
    } else {
        func_800B8B68(self + 4, geo(self, B(self + 0xD0)));
        func_800B8B68(self + 4, geo(self, B(self + 0xD2)));
    }
}
