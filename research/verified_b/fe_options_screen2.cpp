// Front-end screen with a title and six option controls: constructor (0x8001BC08) and initialisation (0x8001BCA4).
// Same layout as fe_options_screen.cpp shifted by 0x10: title +0x34 (text 0x24), controls +0x1D8 + k * 0x90 with
// texts 0x2E, 0x2F, 0xF8, 0xF6, 0xF9, 0xF5, registered through the screen vtable (+0x1C, slots 0x38 / 0x50).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_80013F80(uint8_t *self);                                     // base screen constructor
void func_80010784(uint8_t *label);                                    // FE_CLabel::FE_CLabel
void func_80010E88(uint8_t *control);
void func_80010E74(uint8_t *label, float size);
void func_8001084C(uint8_t *label, int v);
void func_8001083C(uint8_t *label, int text);
}

typedef void (*AddFn)(uint32_t self, uint8_t *control);
typedef void (*ChoiceFn)(uint32_t self, uint8_t *control, int k);

extern "C" uint8_t *func_8001BC08(uint8_t *self) {
    func_80013F80(self);
    W(self + 0x1C) = 0x80190F50u;      // vtable
    func_80010784(self + 0x34);
    func_80010784(self + 0xC0);
    func_80010784(self + 0x14C);
    for (int k = 0; k < 6; k++)
        func_80010E88(self + 0x1D8 + k * 0x90);
    W(self + 0x20) = W(MGR + 0x510);
    W(self + 0x24) = W(MGR + 0x4FC);
    return self;
}

static inline void add_control(uint8_t *self, uint8_t *control) {
    uint32_t vt = W(self + 0x1C);
    ((AddFn)W(vt + 0x3C))((uint32_t)self + SH(vt + 0x38), control);
}

extern "C" void func_8001BCA4(uint8_t *self) {
    float left = F(0x800F214Cu);
    uint8_t *title = self + 0x34;
    uint8_t *c[6];
    for (int k = 0; k < 6; k++)
        c[k] = self + 0x1D8 + k * 0x90;
    W(self + 0x28) = 0;
    W(self + 0x2C) = 0;
    F(self + 0x70) = left;
    F(self + 0x74) = F(0x800F2150u);
    func_80010E74(title, F(0x800F2154u));
    func_8001084C(title, 1);
    func_8001083C(title, 0x24);
    static const int text[6] = {0x2E, 0x2F, 0xF8, 0xF6, 0xF9, 0xF5};
    for (int k = 0; k < 6; k++)
        func_8001083C(c[k], text[k]);
    float y1 = F(0x800F2158u), y4 = F(0x800F2164u), y3 = F(0x800F215Cu), y5 = F(0x800F2160u), x0 = F(0x800F2168u);
    F(c[2] + 0x3C) = left;
    F(c[5] + 0x3C) = left;
    F(c[3] + 0x3C) = left;
    F(c[4] + 0x3C) = left;
    F(c[3] + 0x40) = y3;
    F(c[5] + 0x40) = y5;
    F(c[4] + 0x40) = y4;
    F(c[0] + 0x3C) = x0;
    F(c[1] + 0x3C) = y1;
    F(c[1] + 0x40) = y1;
    F(c[0] + 0x40) = y1;
    F(c[2] + 0x40) = y4;
    static const uint8_t size_order[6] = {0, 1, 3, 5, 2, 4};
    for (int k = 0; k < 6; k++)
        func_80010E74(c[size_order[k]], F(0x800F2154u));
    for (int k = 0; k < 6; k++)
        W(c[k] + 0x44) = 0;
    for (int k = 0; k < 6; k++)
        func_8001084C(c[k], 1);
    add_control(self, title);
    static const uint8_t add_order[6] = {0, 1, 2, 4, 3, 5};
    for (int k = 0; k < 6; k++)
        add_control(self, c[add_order[k]]);
    for (int k = 2; k < 6; k++)
        W(c[k] + 0x48) = 0;
    for (int k = 0; k < 4; k++) {
        uint32_t vt = W(self + 0x1C);
        ((ChoiceFn)W(vt + 0x54))((uint32_t)self + SH(vt + 0x50), c[1], k);
    }
}
