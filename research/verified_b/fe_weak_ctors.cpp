// Compiler-generated (weak) front-end screen constructors placed after the runtime library (0x800E2E7C..0x800E34DC):
// each runs the FE screen base constructor (0x80013F80), installs the screen vtable at +0x1C and then constructs its
// member widget arrays in declaration order -- labels (0x80010784, 0x8C bytes), bitmaps (0x80010684, 0xA0), buttons
// (0x80010E88, 0x90), and the larger list / panel / menu widgets (0x800123B4 0x8F0, 0x80011D70 0x740, 0x8001150C
// 0x2BC, 0x80010F4C 0x5C4, 0x800112E4).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))

typedef void (*Ctor)(uint32_t obj);

extern "C" {
void func_80013F80(uint32_t obj);   // FE screen base constructor
void func_80010784(uint32_t obj);   // FE_CLabel::FE_CLabel
void func_80010684(uint32_t obj);   // FE_CBitmap::FE_CBitmap
void func_80010E88(uint32_t obj);
void func_800123B4(uint32_t obj);
void func_80011D70(uint32_t obj);
void func_8001150C(uint32_t obj);
void func_80010F4C(uint32_t obj);
void func_800112E4(uint32_t obj);

static inline void construct(uint32_t p, int n, uint32_t stride, void (*ctor)(uint32_t)) {
    for (int i = 0; i < n; i++, p += stride)
        ctor(p);
}

uint32_t func_800E2E7C(uint32_t self) {
    func_80013F80(self);
    W(self + 0x1C) = 0x80191430u;
    construct(self + 0x20, 2, 0x8F0, func_800123B4);
    construct(self + 0x1200, 2, 0x740, func_80011D70);
    construct(self + 0x2088, 2, 0x2BC, func_8001150C);
    construct(self + 0x2600, 2, 0xA0, func_80010684);
    construct(self + 0x2740, 2, 0x5C4, func_80010F4C);
    func_80010784(self + 0x32C8);
    func_80010784(self + 0x3354);
    func_80010784(self + 0x33E0);
    func_800112E4(self + 0x346C);
    func_80010684(self + 0x3608);
    return self;
}

uint32_t func_800E2FA0(uint32_t self) {
    func_80013F80(self);
    W(self + 0x1C) = 0x80190FB8u;
    func_80010E88(self + 0x20);
    func_80010784(self + 0xB0);
    func_80010E88(self + 0x13C);
    construct(self + 0x1CC, 4, 0xA0, func_80010684);
    construct(self + 0x44C, 4, 0x8C, func_80010784);
    construct(self + 0x67C, 4, 0x8C, func_80010784);
    construct(self + 0x8AC, 4, 0x8F0, func_800123B4);
    construct(self + 0x2C6C, 4, 0x8C, func_80010784);
    construct(self + 0x2E9C, 4, 0x90, func_80010E88);
    construct(self + 0x30DC, 4, 0x8C, func_80010784);
    construct(self + 0x330C, 4, 0x90, func_80010E88);
    construct(self + 0x354C, 4, 0x8C, func_80010784);
    construct(self + 0x377C, 4, 0x2BC, func_8001150C);
    construct(self + 0x426C, 4, 0x740, func_80011D70);
    func_80010784(self + 0x5F6C);
    func_80010784(self + 0x5FF8);
    func_80010784(self + 0x6084);
    func_80010784(self + 0x6110);
    construct(self + 0x619C, 4, 0xA0, func_80010684);
    for (int i = 0; i < 24; i++)
        B(self + 0x643C + i) = 0;
    return self;
}

static uint32_t panel_screen(uint32_t self, uint32_t vtable) {
    func_80013F80(self);
    W(self + 0x1C) = vtable;
    construct(self + 0x20, 4, 0x8F0, func_800123B4);
    construct(self + 0x23F0, 2, 0x2BC, func_8001150C);
    construct(self + 0x2968, 4, 0x5C4, func_80010F4C);
    construct(self + 0x4078, 4, 0xA0, func_80010684);
    func_80010684(self + 0x42F8);
    func_800112E4(self + 0x4398);
    construct(self + 0x4524, 2, 0x8C, func_80010784);
    func_80010784(self + 0x463C);
    return self;
}

uint32_t func_800E3200(uint32_t self) { return panel_screen(self, 0x80191228u); }
uint32_t func_800E3370(uint32_t self) { return panel_screen(self, 0x80191290u); }
}
