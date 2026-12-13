// Front-end game settings screen: refresh the option texts from the settings (0x80022034) and initialise the
// screen (0x8002229C). Settings: round time W(0x801A5C10) (60, 90, 120 or -1 = unlimited; anything else becomes
// 90), rounds B(0x801A5C14) (1 / 3 / 5), two on/off options W(0x801A5BF8) / W(0x801A5C00) and the colour scheme
// B(0x801A5C15) (0..2). Each option control keeps the chosen index in its byte +0x8C. The option text size
// F(0x80173DA8) is larger for language 3.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SW(a) (*(volatile int32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define K(off) F(0x800F2000u + (off))
#define OPTION_SIZE F(0x80173DA8u)

extern "C" {
int func_8001006C(void);                                               // language
void func_8001083C(uint8_t *label, int text);
void func_80010844(uint8_t *label, int text);
void func_80010E74(uint8_t *label, float size);
void func_8001084C(uint8_t *label, int v);
void func_80011420(uint8_t *control, int a, int b);
}

typedef void (*AddFn)(uint32_t self, uint8_t *control);
typedef void (*ChoiceFn)(uint32_t self, uint8_t *control, int k);
typedef void (*VFn)(uint32_t self);

extern "C" void func_80022034(uint8_t *self) {
    OPTION_SIZE = func_8001006C() == 3 ? K(0x3EC) : K(0x3F0);
    static const uint16_t opt[5] = {0xAC, 0x13C, 0x1CC, 0x25C, 0x2EC};
    for (int k = 0; k < 5; k++)
        func_80010E74(self + opt[k], OPTION_SIZE);
    switch (SW(0x801A5C10u)) {
    case -1:
        func_80010844(self + 0xAC, 0x51);
        B(self + 0x138) = 3;
        break;
    case 0x3C:
        func_80010844(self + 0xAC, 0x4E);
        B(self + 0x138) = 0;
        break;
    case 0x78:
        func_80010844(self + 0xAC, 0x50);
        B(self + 0x138) = 2;
        break;
    default:
        func_80010844(self + 0xAC, 0x4F);
        B(self + 0x138) = 1;
        W(0x801A5C10u) = 0x5A;
        break;
    }
    switch (B(0x801A5C14u)) {
    case 1:
        func_80010844(self + 0x13C, 0x53);
        B(self + 0x1C8) = 0;
        break;
    case 3:
        func_80010844(self + 0x13C, 0x54);
        B(self + 0x1C8) = 1;
        break;
    case 5:
        func_80010844(self + 0x13C, 0x55);
        B(self + 0x1C8) = 2;
        break;
    }
    uint32_t on = W(0x801A5BF8u);
    if (on != 0) {
        func_80010844(self + 0x25C, 0x15);
        B(self + 0x2E8) = 1;
    } else {
        func_80010844(self + 0x25C, 0x16);
        B(self + 0x2E8) = on;
    }
    on = W(0x801A5C00u);
    if (on != 0) {
        func_80010844(self + 0x2EC, 0x15);
        B(self + 0x378) = 1;
    } else {
        func_80010844(self + 0x2EC, 0x16);
        B(self + 0x378) = on;
    }
    uint8_t scheme = B(0x801A5C15u);
    if (scheme <= 2) {
        func_80010844(self + 0x1CC, 0x57 + scheme);
        B(self + 0x258) = scheme;
    }
}

static inline void add(uint8_t *self, uint8_t *control) {
    uint32_t vt = W(self + 0x1C);
    ((AddFn)W(vt + 0x3C))((uint32_t)self + SH(vt + 0x38), control);
}

extern "C" void func_8002229C(uint8_t *self) {
    float x = K(0x3F8);
    F(self + 0x5C) = x;
    F(self + 0x60) = K(0x3FC);
    float y = K(0x3F4);
    uint8_t *title = self + 0x20;
    func_8001083C(title, 0x5C);
    func_80010844(title, 0x24);
    func_80010E74(title, K(0x400));
    func_8001084C(title, 1);
    W(self + 0x74) = 0;
    W(self + 0x64) = 1;
    func_8001083C(self + 0xAC, 0x4D);
    func_80010E74(self + 0xAC, OPTION_SIZE);
    F(self + 0xEC) = y;
    F(self + 0xE8) = x;
    func_8001084C(self + 0xAC, 1);
    float step = K(0x404);
    func_8001083C(self + 0x13C, 0x52);
    func_80010E74(self + 0x13C, OPTION_SIZE);
    y = y + step;
    F(self + 0x17C) = y;
    F(self + 0x178) = x;
    y = y + step;
    func_8001084C(self + 0x13C, 1);
    func_8001083C(self + 0x1CC, 0x56);
    func_80010E74(self + 0x1CC, OPTION_SIZE);
    F(self + 0x20C) = y;
    F(self + 0x208) = x;
    y = y + step;
    func_8001084C(self + 0x1CC, 1);
    func_8001083C(self + 0x25C, 0x109);
    func_80010844(self + 0x25C, 0x15);
    func_80010E74(self + 0x25C, OPTION_SIZE);
    F(self + 0x29C) = y;
    F(self + 0x298) = x;
    y = y + step;
    func_8001084C(self + 0x25C, 1);
    B(self + 0x2E8) = 1;
    func_8001083C(self + 0x2EC, 0xE4);
    func_80010844(self + 0x2EC, 0x15);
    func_80010E74(self + 0x2EC, OPTION_SIZE);
    F(self + 0x32C) = y;
    F(self + 0x328) = x;
    y = y + step;
    func_8001084C(self + 0x2EC, 1);
    y = y + step;
    B(self + 0x378) = 1;
    func_8001083C(self + 0x37C, 0x6B);
    func_80010844(self + 0x37C, 0x24);
    func_80010E74(self + 0x37C, K(0x408));
    F(self + 0x3B8) = x;
    F(self + 0x3BC) = y;
    func_8001084C(self + 0x37C, 1);
    func_80011420(self + 0x40C, 0x4C, 0x4B);
    W(self + 0x450) = 1;
    W(self + 0x454) = 0;
    static const uint16_t order[8] = {0x20, 0x40C, 0xAC, 0x13C, 0x1CC, 0x25C, 0x2EC, 0x37C};
    for (int k = 0; k < 8; k++)
        add(self, self + order[k]);
    for (int k = 0; k < 2; k++) {
        uint32_t vt = W(self + 0x1C);
        ((ChoiceFn)W(vt + 0x54))((uint32_t)self + SH(vt + 0x50), self + 0xAC, k);
    }
    uint32_t vt = W(self + 0x1C);
    ((VFn)W(vt + 0x34))((uint32_t)self + SH(vt + 0x30));
}
