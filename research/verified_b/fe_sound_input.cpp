// Front-end sound screen input (0x80022E38) and the widescreen option refresh (0x80023314).
// Levels 0..10 for music (+0x138) and effects (+0x1C8) are applied to the sound bank immediately as level / 10;
// "done" (+0x1CC) stores them as the saved volumes F(0x801A5C08) / F(0x801A5C0C), B restores the saved volumes.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F2000u + (off))
#define LEVEL_TEXT(v) B(0x80173DACu + (v))

extern "C" {
void func_8001598C(uint32_t fe, int v);
int func_80015994(uint32_t fe);
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_8007AAAC(uint32_t bank, int sound);
void func_8007AD0C(uint32_t bank, float music, float effects);
void func_80010844(uint8_t *label, int text);
}

typedef void (*PadFn)(uint32_t self, int pad);

static inline float level(uint8_t *self, uint32_t off) {
    return (float)(int)(int8_t)B(self + off) / K(0x438);
}

static void apply(uint8_t *self) {
    float a = level(self, 0x1C8);
    float b = level(self, 0x138);
    func_8007AD0C(W(MGR + 0x2D894), a, b);
}

static void up(uint8_t *self, uint32_t off, uint32_t label) {
    int v = B(self + off) + 1;
    B(self + off) = v;
    if ((int8_t)v > 10)
        B(self + off) = 0;
    func_80010844(self + label, LEVEL_TEXT((int8_t)B(self + off)));
    apply(self);
}

static void down(uint8_t *self, uint32_t off, uint32_t label) {
    int v = B(self + off) - 1;
    B(self + off) = v;
    if (v & 0x80)
        B(self + off) = 10;
    func_80010844(self + label, LEVEL_TEXT((int8_t)B(self + off)));
    apply(self);
}

extern "C" int func_80022E38(uint8_t *self) {
    uint32_t pads = W(MGR + 0x4FC);
    func_8001598C(W(MGR + 0x518), 1);
    if (func_80015994(W(MGR + 0x518)) != 0)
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
            func_8007AD0C(W(MGR + 0x2D894), F(0x801A5C0Cu), F(0x801A5C08u));
            return 6;
        }
        if (func_8000650C(pads, 1, p) != 0 || func_8000650C(pads, 4, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            if (W(self) == (uint32_t)(self + 0xAC))
                up(self, 0x138, 0xAC);
            if (W(self) == (uint32_t)(self + 0x13C))
                up(self, 0x1C8, 0x13C);
        }
        if (func_8000650C(pads, 3, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            if (W(self) == (uint32_t)(self + 0xAC))
                down(self, 0x138, 0xAC);
            if (W(self) == (uint32_t)(self + 0x13C))
                down(self, 0x1C8, 0x13C);
        }
        if (func_8000650C(pads, 1, p) != 0 && W(self) == (uint32_t)(self + 0x1CC)) {
            float music = level(self, 0x138);
            F(0x801A5C08u) = music;
            float effects = level(self, 0x1C8);
            F(0x801A5C0Cu) = effects;
            func_8007AD0C(W(MGR + 0x2D894), effects, music);
            return 6;
        }
    }
    return 8;
}

extern "C" void func_80023314(uint8_t *self) {
    uint32_t wide = W(0x801A5BF4u);
    if (wide != 0) {
        func_80010844(self + 0xAC, 0x15);
        B(self + 0x138) = 1;
    } else {
        func_80010844(self + 0xAC, 0x16);
        B(self + 0x138) = wide;
    }
}
