// Front end: single player character select input (0x80023990) and two-team character select initialisation
// (0x80023B44). The single player screen confirms with A (the chosen grid locks, W(+0xA9C), and the player becomes
// the human member on its pad), B unlocks or leaves, left / right move the character grid at +0x20. The two-team
// screen has four character grids (+0x20 + t * 0x11E0 + k * 0x8F0 for team t, member k), each with a marker sprite
// (+0x4078 + t * 0x140 + k * 0xA0) and a name label (+0x2968 + t * 0xB88 + k * 0x5C4).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FE W(MGR + 0x518)
#define K(off) F(0x800F2000u + (off))

extern "C" {
void func_80014408(uint8_t *self);
void func_8001598C(uint32_t fe, int v);
int func_80015994(uint32_t fe);
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_8007AAAC(uint32_t bank, int sound);
void func_8001288C(uint8_t *grid, int a, int b, int c);
void func_80012988(uint8_t *grid, int a, int b, int c);
void func_800103D4(uint8_t *grid, const char *a, const char *b);
void func_80012AD0(uint8_t *grid, int v);
void func_80012AC0(uint8_t *grid, int v);
void func_800127E8(uint8_t *grid, float a, float b);
void func_8001034C(uint8_t *sprite, float sx, float sy);               // sprite scale
void func_80011284(uint8_t *label, float sx, float sy);
void func_8001083C(uint8_t *label, int text);
}

typedef void (*VFn)(uint32_t self);
typedef void (*ChoiceFn)(uint32_t self, uint8_t *control, int k);

extern "C" int func_80023990(uint8_t *self) {
    func_80014408(self);
    uint32_t pads = W(MGR + 0x4FC);
    func_8001598C(FE, 1);
    for (uint8_t p = 0; (int)p < (int)W(pads + 8); p++) {
        if (func_80015994(FE) != 0)
            continue;
        int a = func_8000650C(pads, 1, p);
        if (a != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            W(self + 0xA9C) = 1;
            W(W(self) + 0x50) = 1;
            B(FE + 0x560) = 0;
            B(FE + 0x577) = 1;
            B(FE + 0x56E) = p;
            B(FE + 0x56F) = p;
            return 0x10;
        }
        if (func_8000650C(pads, 2, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 1);
            if (W(self + 0xA9C) == 0)
                return 4;
            W(self + 0xA9C) = a;
            W(W(self) + 0x50) = a;
        }
        if (func_8000650C(pads, 4, p) != 0 && W(self + 0xA9C) == 0)
            func_8001288C(self + 0x20, 0, 0, 1);
        if (func_8000650C(pads, 3, p) != 0 && W(self + 0xA9C) == 0)
            func_80012988(self + 0x20, 0, 0, 1);
    }
    return 0xA;
}

static inline void choice(uint8_t *self, uint8_t *control, int k) {
    uint32_t vt = W(self + 0x1C);
    ((ChoiceFn)W(vt + 0x54))((uint32_t)self + SH(vt + 0x50), control, k);
}

extern "C" void func_80023B44(uint8_t *self) {
    B(self + 0x46D1) = 0;
    B(self + 0x46D2) = 0;
    B(self + 0x46D0) = 0;
    func_800103D4(self + 0x20, (const char *)0x80173DB8u, (const char *)0x80173DC0u);
    func_800103D4(self + 0x910, (const char *)0x80173DC8u, (const char *)0x80173DD0u);
    func_800103D4(self + 0x1200, (const char *)0x80173DD8u, (const char *)0x80173DE0u);
    func_800103D4(self + 0x1AF0, (const char *)0x80173DE8u, (const char *)0x80173DF0u);
    float zero = K(0x478);
    for (int t = 0; t < 2; t++) {
        for (uint8_t k = 0; k != 2; k++) {
            uint32_t g = t * 0x11E0 + k * 0x8F0;
            uint8_t *grid = self + 0x20 + g;
            uint32_t idx = k + t * 0x17;
            func_80012AD0(grid, 0);
            func_80012AC0(grid, B(FE + 0x56B + idx));
            F(self + 0x5C + g) = F(self + 0x4C + g);
            F(self + 0x60 + g) = F(self + 0x50 + g);
            func_800127E8(grid, F(self + 0x54 + g), F(self + 0x58 + g));
            W(self + 0x23E0 + k * 4 + t * 8) = 0;
            W(self + 0x64 + g) = 0;
            uint32_t m = k * 0xA0 + t * 0x140, n = k * 0x5C4 + t * 0xB88;
            W(self + 0x40BC + m) = 1;
            W(self + 0x29AC + n) = 1;
            float x = F(self + 0x5C + g);
            F(self + 0x29A4 + n) = x;
            F(self + 0x40B4 + m) = x;
            float y = F(self + 0x60 + g);
            F(self + 0x29A8 + n) = y;
            F(self + 0x40B8 + m) = y;
            float sx = F(self + 0x54 + g);
            if (sx < zero)
                sx = -sx;
            float sy = F(self + 0x58 + g);
            func_8001034C(self + 0x4078 + m + 0x74, sx, sy);
            func_80011284(self + 0x2968 + n, sx, sy);
            B(FE + 0x564 + idx) = 0;
        }
        uint8_t *obj = self + 0x23F0 + t * 0x2BC;
        uint32_t vt = W(obj + 0x70);
        ((VFn)W(vt + 0x24))((uint32_t)obj + SH(vt + 0x20));
        W(self + 0x2434 + t * 0x2BC) = 0;
        F(self + 0x242C + t * 0x2BC) = F(self + 0x5C + t * 0x11E0) - K(0x47C);
        F(self + 0x2430 + t * 0x2BC) = F(self + 0x60 + t * 0x11E0) + K(0x480);
    }
    func_8001083C(self + 0x4524, 0x78);
    func_8001083C(self + 0x45B0, 0x79);
    F(self + 0x4560) = F(self + 0x5C);
    float d = K(0x484);
    W(self + 0x18) = 1;
    W(self + 0x4568) = 1;
    F(self + 0x4564) = F(self + 0x60) - d;
    F(self + 0x45EC) = F(self + 0x123C);
    F(self + 0x45F0) = F(self + 0x1240) - d;
    W(self + 0x46CC) = 0;
    W(self + 0x45F4) = 0;
    W(self + 0x4680) = 0;
    W(self + 0x46C8) = 0;
    choice(self, self + 0x20, 0);
    choice(self, self + 0x910, 0);
    choice(self, self + 0x1200, 1);
    choice(self, self + 0x1AF0, 1);
}
