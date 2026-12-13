// Front end: two-team character select, second variant (0x80024E1C initialisation, 0x80025248 control creation).
// Same as fe_char_select.cpp / fe_char_select2.cpp for the other team mode: its own name shaders (0x80173DF8 ..),
// team texts 0x71 / 0x72, constants, marker / backdrop shaders and registration order.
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
void func_80010E74(uint8_t *label, float size);
void func_8001084C(uint8_t *label, int v);
void func_80012434(uint8_t *grid);
void func_80010700(uint8_t *bitmap, uint32_t gds, const char *shader);
void func_80011420(uint8_t *control, int a, int b);
}

typedef void (*VFn)(uint32_t self);
typedef void (*AddFn)(uint32_t self, uint8_t *control);
typedef void (*ChoiceFn)(uint32_t self, uint8_t *control, int k);

static inline void choice(uint8_t *self, uint8_t *control, int k) {
    uint32_t vt = W(self + 0x1C);
    ((ChoiceFn)W(vt + 0x54))((uint32_t)self + SH(vt + 0x50), control, k);
}

extern "C" void func_80024E1C(uint8_t *self) {
    B(self + 0x46C9) = 0;
    B(self + 0x46C8) = 0;
    func_800103D4(self + 0x20, (const char *)0x80173DF8u, (const char *)0x80173E00u);
    func_800103D4(self + 0x910, (const char *)0x80173E08u, (const char *)0x80173E10u);
    func_800103D4(self + 0x1200, (const char *)0x80173E18u, (const char *)0x80173E20u);
    func_800103D4(self + 0x1AF0, (const char *)0x80173E28u, (const char *)0x80173E30u);
    float zero = K(0x4C4);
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
        F(self + 0x242C + t * 0x2BC) = F(self + 0x5C + t * 0x11E0) - K(0x4C8);
        F(self + 0x2430 + t * 0x2BC) = F(self + 0x60 + t * 0x11E0) + K(0x4CC);
    }
    W(self + 0x18) = 1;
    func_8001083C(self + 0x4524, 0x71);
    func_8001083C(self + 0x45B0, 0x72);
    float d = K(0x4D0);
    F(self + 0x4560) = F(self + 0x5C);
    F(self + 0x4564) = F(self + 0x60) - d;
    F(self + 0x45EC) = F(self + 0x123C);
    F(self + 0x45F0) = F(self + 0x1240) - d;
    W(self + 0x45F4) = 1;
    W(self + 0x4568) = 1;
    W(self + 0x4680) = 0;
    choice(self, self + 0x20, 0);
    choice(self, self + 0x910, 0);
    choice(self, self + 0x1200, 1);
    choice(self, self + 0x1AF0, 1);
    W(self + 0x46D0) = 0;
    W(self + 0x46CC) = 0;
}

static inline void add(uint8_t *self, uint8_t *control) {
    uint32_t vt = W(self + 0x1C);
    ((AddFn)W(vt + 0x3C))((uint32_t)self + SH(vt + 0x38), control);
}

extern "C" void func_80025248(uint8_t *self) {
    for (uint8_t t = 0; t != 2; t++) {
        uint8_t *label = self + 0x4524 + t * 0x8C;
        func_80010E74(label, K(0x4E4));
        func_8001084C(label, 1);
        W(self + 0x4578 + t * 0x8C) = 1;
        for (uint8_t k = 0; k != 2; k++) {
            uint8_t *grid = self + 0x20 + t * 0x11E0 + k * 0x8F0;
            func_80012434(grid);
            W(self + 0x68 + k * 0x8F0 + t * 0x11E0) = 1;
            add(self, grid);
            add(self, self + 0x2968 + t * 0xB88 + k * 0x5C4);
            uint8_t *marker = self + 0x4078 + t * 0x140 + k * 0xA0;
            func_80010700(marker, W(MGR + 0x518) + 0x468, (const char *)0x800F24D4u);
            add(self, marker);
        }
        B(self + 0x26A4 + t * 0x2BC) = t;
        add(self, self + 0x23F0 + t * 0x2BC);
    }
    func_80010700(self + 0x42F8, W(MGR + 0x518) + 0x468, (const char *)0x800F24DCu);
    float x = K(0x4E8);
    F(self + 0x4334) = x;
    F(self + 0x4338) = K(0x4EC);
    func_8001034C(self + 0x436C, K(0x4F0), K(0x4F0));
    func_80011420(self + 0x4398, 0x4A, 0x4B);
    F(self + 0x4678) = x;
    W(self + 0x43E0) = 0;
    F(self + 0x467C) = K(0x4F4);
    func_80010E74(self + 0x463C, K(0x4F8));
    W(self + 0x4680) = 0;
    func_8001084C(self + 0x463C, 1);
    func_8001083C(self + 0x463C, 0x107);
    static const uint16_t order[5] = {0x42F8, 0x4398, 0x4524, 0x45B0, 0x463C};
    for (int k = 0; k < 5; k++)
        add(self, self + order[k]);
    uint32_t vt = W(self + 0x1C);
    ((VFn)W(vt + 0x34))((uint32_t)self + SH(vt + 0x30));
}
