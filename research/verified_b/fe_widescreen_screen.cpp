// Front end: widescreen option screen (0x80023374 init, 0x80023588 input) and two character select screen
// initialisations (0x800237DC single player, 0x800238C0). The widescreen screen toggles B(+0x138) and writes it to
// W(0x801A5BF4) when "done" (+0x13C) is confirmed.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FE W(MGR + 0x518)
#define K(off) F(0x800F2000u + (off))

extern "C" {
void func_8001083C(uint8_t *label, int text);
void func_80010844(uint8_t *label, int text);
void func_80010E74(uint8_t *label, float size);
void func_8001084C(uint8_t *label, int v);
void func_80011420(uint8_t *control, int a, int b);
void func_8001598C(uint32_t fe, int v);
int func_80015994(uint32_t fe);
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_8007AAAC(uint32_t bank, int sound);
void func_80014460(uint8_t *self);
void func_80012434(uint8_t *grid);
void func_80012AC0(uint8_t *grid, int v);
void func_80012B50(uint8_t *grid, int v);
void func_800127E8(uint8_t *grid, float a, float b);
}

typedef void (*AddFn)(uint32_t self, uint8_t *control);
typedef void (*ChoiceFn)(uint32_t self, uint8_t *control, int k);
typedef void (*PadFn)(uint32_t self, int pad);
typedef void (*VFn)(uint32_t self);

static inline void add(uint8_t *self, uint8_t *control) {
    uint32_t vt = W(self + 0x1C);
    ((AddFn)W(vt + 0x3C))((uint32_t)self + SH(vt + 0x38), control);
}

static inline void choice(uint8_t *self, uint8_t *control, int k) {
    uint32_t vt = W(self + 0x1C);
    ((ChoiceFn)W(vt + 0x54))((uint32_t)self + SH(vt + 0x50), control, k);
}

extern "C" void func_80023374(uint8_t *self) {
    float x = K(0x440);
    F(self + 0x5C) = x;
    F(self + 0x60) = K(0x444);
    float y = K(0x43C);
    uint8_t *title = self + 0x20;
    func_8001083C(title, 0x5B);
    func_80010844(title, 0x24);
    func_80010E74(title, K(0x448));
    func_8001084C(title, 1);
    W(self + 0x74) = 0;
    W(self + 0x64) = 1;
    func_8001083C(self + 0xAC, 0x14);
    func_80010844(self + 0xAC, 0x16);
    func_80010E74(self + 0xAC, K(0x44C));
    F(self + 0xEC) = y;
    F(self + 0xE8) = x;
    func_8001084C(self + 0xAC, 1);
    B(self + 0x138) = 0;
    float dy = K(0x450);
    y = y + dy;
    y = y + dy;
    func_8001083C(self + 0x13C, 0x6B);
    func_80010844(self + 0x13C, 0x24);
    func_80010E74(self + 0x13C, K(0x44C));
    F(self + 0x178) = x;
    F(self + 0x17C) = y;
    func_8001084C(self + 0x13C, 1);
    func_80011420(self + 0x1CC, 0x4C, 0x4B);
    W(self + 0x210) = 1;
    W(self + 0x214) = 0;
    add(self, title);
    add(self, self + 0x1CC);
    add(self, self + 0xAC);
    add(self, self + 0x13C);
    choice(self, self + 0xAC, 0);
    choice(self, self + 0xAC, 1);
    uint32_t vt = W(self + 0x1C);
    ((VFn)W(vt + 0x34))((uint32_t)self + SH(vt + 0x30));
}

extern "C" int func_80023588(uint8_t *self) {
    uint32_t pads = W(MGR + 0x4FC);
    func_8001598C(FE, 1);
    if (func_80015994(FE) != 0)
        return 8;
    for (uint8_t p = 0; p != 4; p++) {
        if (func_8000650C(pads, 6, p) != 0) {
            uint32_t vt = W(self + 0x1C);
            ((PadFn)W(vt + 0x44))((uint32_t)self + SH(vt + 0x40), p);
        }
        if (func_8000650C(pads, 5, p) != 0) {
            uint32_t vt = W(self + 0x1C);
            ((PadFn)W(vt + 0x4C))((uint32_t)self + SH(vt + 0x48), p);
        }
        if (func_8000650C(pads, 2, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 1);
            return 6;
        }
        if (func_8000650C(pads, 4, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            if (W(self) == (uint32_t)(self + 0xAC))
                B(self + 0x138) = 1;
        }
        if (func_8000650C(pads, 3, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            if (W(self) == (uint32_t)(self + 0xAC))
                B(self + 0x138) = 0;
        }
        if (func_8000650C(pads, 1, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            if (W(self) == (uint32_t)(self + 0xAC))
                B(self + 0x138) = B(self + 0x138) == 1 ? 0 : 1;
            if (W(self) == (uint32_t)(self + 0x13C)) {
                W(0x801A5BF4u) = B(self + 0x138) == 1;
                return 6;
            }
        }
    }
    int8_t v = B(self + 0x138);
    if (v == 0)
        func_80010844(self + 0xAC, 0x16);
    else if (v == 1)
        func_80010844(self + 0xAC, 0x15);
    return 9;
}

extern "C" void func_800237DC(uint8_t *self) {
    uint8_t *grid = self + 0x20;
    func_80014460(self);
    func_80012434(grid);
    B(FE + 0x563) = 1;
    B(FE + 0x57A) = 1;
    B(FE + 0x560) = 0;
    B(FE + 0x577) = 1;
    uint8_t c = B(FE + 0x56B);
    if ((uint32_t)(c - 8) <= 1) {
        func_80012AC0(grid, 0);
        B(FE + 0x56B) = 0;
    } else {
        func_80012AC0(grid, c);
    }
    W(self + 0x18) = 0;
    choice(self, self + 0x20, 0);
    W(self + 0xA9C) = 0;
    W(self + 0xAA0) = 0;
}

extern "C" void func_800238C0(uint8_t *self) {
    float v = K(0x464);
    uint8_t *grid = self + 0x20;
    F(self + 0x5C) = v;
    F(self + 0x60) = v;
    func_80012434(grid);
    func_80012B50(grid, 1);
    func_800127E8(grid, K(0x468), K(0x468));
    W(self + 0x64) = 1;
    func_80012AC0(grid, B(FE + 0x56B));
    func_80011420(self + 0x910, 0x4A, 0x4B);
    add(self, grid);
    add(self, self + 0x910);
}
