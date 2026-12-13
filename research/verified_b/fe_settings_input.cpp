// Front-end game settings screen input (0x8002260C) and the sound screen (0x80022B34 refresh, 0x80022BDC init).
// Settings input: A / right step the focused option forwards, left backwards (round time 0..3, rounds 0..2, colour
// scheme 0..2, two toggles); A on "done" (+0x37C) writes them back to the settings (see fe_settings_screen.cpp)
// and leaves (6); B leaves without saving. The sound screen shows the music / effects volumes
// (F(0x801A5C08) / F(0x801A5C0C), scaled to a level 0..n whose text id comes from 0x80173DAC).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F2000u + (off))

extern "C" {
void func_8001598C(uint32_t fe, int v);
int func_80015994(uint32_t fe);
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_8007AAAC(uint32_t bank, int sound);
void func_80010844(uint8_t *label, int text);
void func_8001083C(uint8_t *label, int text);
void func_80010E74(uint8_t *label, float size);
void func_8001084C(uint8_t *label, int v);
void func_80011420(uint8_t *control, int a, int b);
}

typedef void (*PadFn)(uint32_t self, int pad);
typedef void (*AddFn)(uint32_t self, uint8_t *control);
typedef void (*ChoiceFn)(uint32_t self, uint8_t *control, int k);
typedef void (*VFn)(uint32_t self);

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static void step(uint8_t *self, uint32_t off, int dir, int top) {
    int v = dir + B(self + off);
    B(self + off) = v;
    if (v & 0x80)
        B(self + off) = top;
    if ((int8_t)B(self + off) > top)
        B(self + off) = 0;
}

extern "C" int func_8002260C(uint8_t *self) {
    uint32_t pads = W(MGR + 0x4FC);
    func_8001598C(W(MGR + 0x518), 1);
    if (func_80015994(W(MGR + 0x518)) != 0)
        return 7;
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
        int dir = 1, change = 0;
        if (func_8000650C(pads, 1, p) != 0 || func_8000650C(pads, 4, p) != 0)
            change = 1;
        if (func_8000650C(pads, 3, p) != 0) {
            dir = -1;
            change = 1;
        }
        if (change) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            if (W(self) == (uint32_t)(self + 0xAC))
                step(self, 0x138, dir, 3);
            if (W(self) == (uint32_t)(self + 0x13C))
                step(self, 0x1C8, dir, 2);
            if (W(self) == (uint32_t)(self + 0x1CC))
                step(self, 0x258, dir, 2);
            if (W(self) == (uint32_t)(self + 0x25C))
                B(self + 0x2E8) = B(self + 0x2E8) == 1 ? 0 : 1;
            if (W(self) == (uint32_t)(self + 0x2EC))
                B(self + 0x378) = B(self + 0x378) == 1 ? 0 : 1;
        }
        if (func_8000650C(pads, 1, p) != 0 && W(self) == (uint32_t)(self + 0x37C)) {
            W(0x801A5BF8u) = B(self + 0x2E8) == 1;
            W(0x801A5C00u) = B(self + 0x378) == 1;
            B(0x801A5C15u) = B(self + 0x258);
            switch ((int8_t)B(self + 0x1C8)) {
            case 0: B(0x801A5C14u) = 1; break;
            case 1: B(0x801A5C14u) = 3; break;
            case 2: B(0x801A5C14u) = 5; break;
            }
            switch ((int8_t)B(self + 0x138)) {
            case 0: W(0x801A5C10u) = 0x3C; break;
            case 1: W(0x801A5C10u) = 0x5A; break;
            case 2: W(0x801A5C10u) = 0x78; break;
            case 3: W(0x801A5C10u) = 0xFFFFFFFFu; break;
            }
            return 6;
        }
    }
    int8_t v = B(self + 0x138);
    if (v >= 0 && v <= 3)
        func_80010844(self + 0xAC, 0x4E + v);
    v = B(self + 0x1C8);
    if (v >= 0 && v <= 2)
        func_80010844(self + 0x13C, 0x53 + v);
    v = B(self + 0x258);
    if (v >= 0 && v <= 2)
        func_80010844(self + 0x1CC, 0x57 + v);
    v = B(self + 0x2E8);
    if (v == 0)
        func_80010844(self + 0x25C, 0x16);
    else if (v == 1)
        func_80010844(self + 0x25C, 0x15);
    v = B(self + 0x378);
    if (v == 0)
        func_80010844(self + 0x2EC, 0x16);
    else if (v == 1)
        func_80010844(self + 0x2EC, 0x15);
    return 7;
}

extern "C" void func_80022B34(uint8_t *self) {
    float scale = K(0x40C), round_ = K(0x410);
    int level = (int)fmadds(F(0x801A5C08u), scale, round_);
    B(self + 0x138) = level;
    func_80010844(self + 0xAC, B(0x80173DACu + (int8_t)level));
    level = (int)fmadds(F(0x801A5C0Cu), scale, round_);
    B(self + 0x1C8) = level;
    func_80010844(self + 0x13C, B(0x80173DACu + (int8_t)level));
}

static inline void add(uint8_t *self, uint8_t *control) {
    uint32_t vt = W(self + 0x1C);
    ((AddFn)W(vt + 0x3C))((uint32_t)self + SH(vt + 0x38), control);
}

extern "C" void func_80022BDC(uint8_t *self) {
    float x = K(0x418);
    F(self + 0x5C) = x;
    F(self + 0x60) = K(0x41C);
    float y = K(0x414);
    uint8_t *title = self + 0x20;
    func_8001083C(title, 0x5A);
    func_80010844(title, 0x24);
    func_80010E74(title, K(0x420));
    func_8001084C(title, 1);
    W(self + 0x74) = 0;
    W(self + 0x64) = 1;
    func_8001083C(self + 0xAC, 0x5D);
    func_80010E74(self + 0xAC, K(0x424));
    F(self + 0xEC) = y;
    F(self + 0xE8) = x;
    func_8001084C(self + 0xAC, 1);
    float dy = K(0x428);
    func_8001083C(self + 0x13C, 0x5E);
    y = y + dy;
    func_80010E74(self + 0x13C, K(0x424));
    F(self + 0x17C) = y;
    F(self + 0x178) = x;
    y = y + dy;
    func_8001084C(self + 0x13C, 1);
    y = y + dy;
    func_8001083C(self + 0x1CC, 0x6B);
    func_80010844(self + 0x1CC, 0x24);
    func_80010E74(self + 0x1CC, K(0x424));
    F(self + 0x208) = x;
    F(self + 0x20C) = y;
    func_8001084C(self + 0x1CC, 1);
    func_80011420(self + 0x25C, 0x4C, 0x4B);
    W(self + 0x2A0) = 1;
    W(self + 0x2A4) = 0;
    static const uint16_t order[5] = {0x20, 0x25C, 0xAC, 0x13C, 0x1CC};
    for (int k = 0; k < 5; k++)
        add(self, self + order[k]);
    for (int k = 0; k < 2; k++) {
        uint32_t vt = W(self + 0x1C);
        ((ChoiceFn)W(vt + 0x54))((uint32_t)self + SH(vt + 0x50), self + 0xAC, k);
    }
    uint32_t vt = W(self + 0x1C);
    ((VFn)W(vt + 0x34))((uint32_t)self + SH(vt + 0x30));
}
