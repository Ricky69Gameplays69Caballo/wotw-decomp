// Front-end layout table (0x8001D72C) and a screen that applies it (0x8001D9C4). The table at 0x80173D40 .. 0x80173D70
// holds text sizes and positions; the defaults are overridden per language (func_8001006C: 1 .. 5) where the
// translated texts need more room.
#include <stdint.h>

#define F(a) (*(volatile float *)(uint32_t)(a))
#define L(off) F(0x80173D00u + (off))
#define K(off) F(0x800F2000u + (off))

extern "C" {
int func_8001006C(void);                                               // language
void func_80010E74(uint8_t *label, float size);
}

extern "C" void func_8001D72C(void) {
    L(0x4C) = K(0x17C);
    L(0x5C) = K(0x180);
    L(0x60) = K(0x184);
    L(0x64) = K(0x188);
    L(0x68) = K(0x18C);
    L(0x70) = K(0x190);
    L(0x54) = K(0x194);
    L(0x44) = K(0x198);
    L(0x40) = K(0x19C);
    L(0x48) = K(0x1A0);
    L(0x58) = K(0x1A8);
    L(0x6C) = K(0x190);
    L(0x50) = K(0x1A4);
    switch (func_8001006C()) {
    case 3:
        L(0x68) = K(0x1AC);
        L(0x60) = K(0x1B0);
        L(0x4C) = K(0x1B4);
        L(0x58) = K(0x1B8);
        L(0x6C) = K(0x1BC);
        L(0x44) = K(0x1C0);
        break;
    case 1:
        L(0x68) = K(0x1AC);
        L(0x60) = K(0x1B0);
        L(0x40) = K(0x1C4);
        L(0x44) = K(0x1C8);
        break;
    case 2:
        L(0x5C) = K(0x1CC);
        L(0x68) = K(0x1A4);
        L(0x60) = K(0x1D0);
        L(0x64) = K(0x1D4);
        L(0x6C) = K(0x1D8);
        break;
    case 5:
        L(0x68) = K(0x1A4);
        L(0x60) = K(0x1D0);
        L(0x54) = K(0x1DC);
        L(0x40) = K(0x1E0);
        L(0x44) = K(0x1C8);
        L(0x48) = K(0x1E4);
        break;
    case 4:
        L(0x68) = K(0x1A4);
        L(0x60) = K(0x1D0);
        L(0x4C) = K(0x1E8);
        L(0x58) = K(0x1EC);
        L(0x50) = K(0x1F0);
        L(0x70) = K(0x1AC);
        L(0x54) = K(0x1F4);
        L(0x40) = K(0x1E0);
        L(0x44) = K(0x1F8);
        L(0x48) = K(0x1FC);
        break;
    }
}

extern "C" void func_8001D9C4(uint8_t *self) {
    func_8001D72C();
    F(self + 0x5FA8) = L(0x40);
    F(self + 0x6034) = L(0x44);
    F(self + 0x60C0) = L(0x48);
    func_80010E74(self + 0x20, K(0x200));
    func_80010E74(self + 0xB0, L(0x4C));
    func_80010E74(self + 0x13C, K(0x200));
    func_80010E74(self + 0x5F6C, L(0x54));
    func_80010E74(self + 0x5F6C, L(0x54));
    func_80010E74(self + 0x5FF8, L(0x54));
    func_80010E74(self + 0x6084, L(0x54));
    func_80010E74(self + 0x6110, K(0x204));
    for (int k = 0; k < 4; k++) {
        func_80010E74(self + 0x44C + k * 0x8C, L(0x50));
        func_80010E74(self + 0x2C6C + k * 0x8C, K(0x208));
        func_80010E74(self + 0x2E9C + k * 0x90, K(0x20C));
        func_80010E74(self + 0x30DC + k * 0x8C, K(0x208));
        func_80010E74(self + 0x330C + k * 0x90, K(0x210));
        func_80010E74(self + 0x354C + k * 0x8C, K(0x208));
    }
    float a = K(0x214), b = K(0x218), c = K(0x21C), d = K(0x220), e = K(0x224);
    for (int k = 0; k < 4; k++) {
        F(self + 0x48C + k * 0x8C) = a;
        F(self + 0x8EC + k * 0x8F0) = b;
        F(self + 0x2EDC + k * 0x90) = c;
        F(self + 0x334C + k * 0x90) = d;
        F(self + 0x37BC + k * 0x2BC) = e;
        func_80010E74(self + 0x2E9C + k * 0x90, L(0x6C));
        func_80010E74(self + 0x330C + k * 0x90, L(0x70));
    }
    F(self + 0x5C) = L(0x5C);
    func_80010E74(self + 0x20, L(0x68));
    func_80010E74(self + 0x13C, K(0x20C));
    float x = K(0x228);
    float y = L(0x60) + x;
    F(self + 0xF0) = L(0x58);
    F(self + 0x6150) = K(0x230);
    F(self + 0x60) = y;
    F(self + 0x17C) = x;
    F(self + 0x60C4) = K(0x22C);
    F(self + 0x5FAC) = K(0x22C);
    F(self + 0x6038) = K(0x22C);
}
