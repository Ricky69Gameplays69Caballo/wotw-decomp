// Front end: game mode select screen input (0x800270FC), render hook (0x80027340) and enter (0x80027360).
// The mode byte +0xAC (2..5, text 0x5F + mode) wraps when stepped; A on "start" (+0xB0) stores it as the game mode
// B(MGR+0x2CA). The enter routine hands the human pads to the input layer and sets the layout for language 3.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FE W(MGR + 0x518)
#define K(off) F(0x800F2000u + (off))

extern "C" {
void func_8001598C(uint32_t fe, int v);
void func_80014408(uint8_t *self);
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_8007AAAC(uint32_t bank, int sound);
void func_8000668C(uint32_t pads, int v);
void func_80009190(uint32_t p, int mask);
void func_80010844(uint8_t *label, int text);
void func_800143B4(uint8_t *self);
int func_8001006C(void);                                               // language
void func_80010E74(uint8_t *label, float size);
}

typedef void (*PadFn)(uint32_t self, int pad);

extern "C" int func_800270FC(uint8_t *self) {
    uint32_t pads = W(MGR + 0x4FC);
    int dir = 0, change = 0;
    func_8001598C(FE, 1);
    func_80014408(self);
    for (int p = 0; p <= 3; p++) {
        if (func_8000650C(pads, 6, p) != 0) {
            uint32_t vt = W(self + 0x1C);
            ((PadFn)W(vt + 0x44))((uint32_t)self + SH(vt + 0x40), (uint8_t)p);
        }
        if (func_8000650C(pads, 5, p) != 0) {
            uint32_t vt = W(self + 0x1C);
            ((PadFn)W(vt + 0x4C))((uint32_t)self + SH(vt + 0x48), (uint8_t)p);
        }
        if (func_8000650C(pads, 2, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 1);
            func_8000668C(pads, 0);
            func_80009190(MGR + 0x500, 0);
            return 0xB;
        }
        if (func_8000650C(pads, 1, p) != 0 && W(self) == (uint32_t)(self + 0xB0)) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            B(MGR + 0x2CA) = B(self + 0xAC);
            return 0x10;
        }
        if (func_8000650C(pads, 1, p) != 0 || func_8000650C(pads, 4, p) != 0) {
            dir = 1;
            change = 1;
        }
        if (func_8000650C(pads, 3, p) != 0) {
            dir = -1;
            change = 1;
        }
    }
    if (change) {
        func_8007AAAC(W(MGR + 0x2D894), 0x13);
        if (W(self) == (uint32_t)(self + 0x20)) {
            int v = dir + B(self + 0xAC);
            B(self + 0xAC) = v;
            if ((int8_t)v <= 1)
                B(self + 0xAC) = 5;
            if ((int8_t)B(self + 0xAC) > 5)
                B(self + 0xAC) = 2;
        }
        func_80010844(self + 0x20, (uint8_t)(B(self + 0xAC) + 0x5F));
    }
    return 0xC;
}

extern "C" void func_80027340(uint8_t *self) {
    func_800143B4(self);
}

extern "C" void func_80027360(uint8_t *self) {
    uint8_t mask = 0;
    uint32_t fe = FE;
    uint8_t teams = B(fe + 0x5BC);
    for (uint8_t t = 0; t < teams; t++) {
        uint32_t rec = fe + 0x560 + t * 0x17;
        uint8_t n = B(rec + 3);
        for (uint8_t j = 0; j < n; j++)
            if (B(rec + j) == 0)
                mask |= 1 << B(rec + 0xE + j);
    }
    func_80009190(MGR + 0x500, mask);
    F(0x80173E7Cu) = K(0x594);
    F(0x80173E78u) = K(0x598);
    if (func_8001006C() == 3) {
        float x = K(0x59C), s = K(0x5A0);
        F(0x80173E7Cu) = x;
        F(self + 0xF0) = x;
        F(0x80173E78u) = s;
        func_80010E74(self + 0xB4, s);
    }
}
