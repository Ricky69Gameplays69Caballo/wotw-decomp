// Front-end screen with a title and seven option controls: constructor (0x80019CA8) and initialisation
// (0x80019D4C). The title (+0x24) shows text 0x24, the controls (+0x1C8 + k * 0x90) texts 0x2E, 0x2F, 0xF7, 0xF8,
// 0xF6, 0xF5, 0xF9; all are registered with the screen through its vtable (+0x1C: slot 0x38 add control, slot 0x50
// add a choice to a control).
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

extern "C" uint8_t *func_80019CA8(uint8_t *self) {
    func_80013F80(self);
    W(self + 0x1C) = 0x80190EE8u;      // vtable
    func_80010784(self + 0x24);
    func_80010784(self + 0xB0);
    func_80010784(self + 0x13C);
    for (int k = 0; k < 7; k++)
        func_80010E88(self + 0x1C8 + k * 0x90);
    W(self + 0x5B8) = W(MGR + 0x510);
    W(self + 0x5BC) = W(MGR + 0x4FC);
    return self;
}

static inline void add_control(uint8_t *self, uint8_t *control) {
    uint32_t vt = W(self + 0x1C);
    ((AddFn)W(vt + 0x3C))((uint32_t)self + SH(vt + 0x38), control);
}

extern "C" void func_80019D4C(uint8_t *self) {
    float left = F(0x800F2120u);
    uint8_t *title = self + 0x24;
    uint8_t *c[7];
    for (int k = 0; k < 7; k++)
        c[k] = self + 0x1C8 + k * 0x90;
    W(self + 0x20) = 0;
    W(self + 0x5C0) = 0;
    F(self + 0x60) = left;
    F(self + 0x64) = F(0x800F2124u);
    func_80010E74(title, F(0x800F2128u));
    func_8001084C(title, 1);
    func_8001083C(title, 0x24);
    static const int text[7] = {0x2E, 0x2F, 0xF7, 0xF8, 0xF6, 0xF5, 0xF9};
    for (int k = 0; k < 7; k++)
        func_8001083C(c[k], text[k]);
    float y0 = F(0x800F212Cu), y3 = F(0x800F2138u), y4 = F(0x800F2130u), y5 = F(0x800F2134u), x0 = F(0x800F213Cu);
    F(self + 0x3B4) = left;
    F(self + 0x324) = left;
    F(self + 0x4D4) = left;
    F(self + 0x444) = left;
    F(self + 0x564) = left;
    F(self + 0x448) = y4;
    F(self + 0x4D8) = y5;
    F(self + 0x328) = y3;
    F(self + 0x204) = x0;
    F(self + 0x294) = y0;
    F(self + 0x298) = y0;
    F(self + 0x208) = y0;
    F(self + 0x3B8) = y3;
    F(self + 0x568) = y3;
    static const uint8_t size_order[7] = {0, 1, 4, 5, 3, 6, 2};
    for (int k = 0; k < 7; k++)
        func_80010E74(c[size_order[k]], F(0x800F2128u));
    for (int k = 0; k < 7; k++)
        W(c[k] + 0x44) = 0;
    static const uint8_t show_order[7] = {0, 1, 3, 2, 4, 5, 6};
    for (int k = 0; k < 7; k++)
        func_8001084C(c[show_order[k]], 1);
    add_control(self, title);
    static const uint8_t add_order[7] = {0, 1, 2, 3, 6, 4, 5};
    for (int k = 0; k < 7; k++)
        add_control(self, c[add_order[k]]);
    for (int k = 2; k < 7; k++)
        W(c[k] + 0x48) = 0;
    for (int k = 0; k < 4; k++) {
        uint32_t vt = W(self + 0x1C);
        ((ChoiceFn)W(vt + 0x54))((uint32_t)self + SH(vt + 0x50), c[1], k);
    }
}
