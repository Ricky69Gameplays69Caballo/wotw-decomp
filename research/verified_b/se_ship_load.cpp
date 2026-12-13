// CShipSE::LoadAndInitialiseData (0x80073FEC). Loads the three squid meshes (GFX\SHIP\SQUID1..3) into the sail
// slots and sets up their animation state, fills in the eight cannon blast zones (+0x91DC, 0x30 bytes each: two
// corners, then the zone's mode and axis values, all from the constant table at 0x800F6580), loads the event's
// effect file, looks up the three sea models and clears their lifts.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F6000u + (off))

extern "C" {
int func_800825F8(char *buf, const char *fmt, ...);                    // sprintf
void func_8003EAFC(char *name, uint8_t *mesh);
uint16_t func_800AF42C(uint8_t *mesh, int a);
uint16_t func_800AF400(uint8_t *mesh, uint16_t a);
void func_8000C314(uint8_t *dst, const char *file);
uint8_t func_800B6CC8(uint32_t scene, const char *name);
}

#define ZONE(z, a, b, c, d, e, f, g, h, i, j, k, l)                                       \
    do {                                                                                  \
        uint8_t *r_ = self + 0x91DC + (z) * 0x30;                                         \
        F(r_ + 0x00) = K(a); F(r_ + 0x04) = K(b); F(r_ + 0x08) = K(c); F(r_ + 0x0C) = K(d); \
        F(r_ + 0x10) = K(e); F(r_ + 0x14) = K(f); F(r_ + 0x18) = K(g); F(r_ + 0x1C) = K(h); \
        F(r_ + 0x20) = K(i); F(r_ + 0x24) = K(j); F(r_ + 0x28) = K(k); F(r_ + 0x2C) = K(l); \
    } while (0)

extern "C" void func_80073FEC(uint8_t *self) {
    char name[0x40];
    for (uint8_t i = 0; i != 3;) {
        uint32_t o = i * 0x309C;
        i++;
        func_800825F8(name, (const char *)0x800F653Cu, i);
        uint8_t *mesh = self + o + 4;
        func_8003EAFC(name, mesh);
        W(self + 0x204C + o) = 0;
        H(self + o + 0x206A) = 0;
        H(self + o + 0x206E) = 0x20;
        B(self + o + 0x206C) = 0xFF;
        H(self + o + 0x2076) = 0xFFFF;
        uint16_t r = func_800AF42C(mesh, 1);
        H(self + o + 0x2068) = r;
        H(self + o + 0x3092) = func_800AF400(mesh, r);
        B(self + o + 0x3098) = 1;
    }
    ZONE(0, 0x580, 0x584, 0x588, 0x5E0, 0x584, 0x5E4, 0x5C4, 0x584, 0x5C8, 0x5C4, 0x584, 0x5D4);
    ZONE(1, 0x58C, 0x584, 0x590, 0x5E8, 0x584, 0x5EC, 0x5C4, 0x584, 0x5CC, 0x5C4, 0x584, 0x5D8);
    ZONE(2, 0x594, 0x584, 0x598, 0x5F0, 0x584, 0x5F4, 0x584, 0x584, 0x584, 0x584, 0x584, 0x584);
    ZONE(3, 0x59C, 0x584, 0x5A0, 0x5F8, 0x584, 0x5FC, 0x5C4, 0x584, 0x5C4, 0x5C4, 0x584, 0x5C8);
    ZONE(4, 0x5A4, 0x584, 0x5A8, 0x600, 0x584, 0x604, 0x584, 0x584, 0x584, 0x584, 0x584, 0x584);
    ZONE(5, 0x5AC, 0x584, 0x5B0, 0x608, 0x584, 0x60C, 0x5C4, 0x584, 0x5D0, 0x5C4, 0x584, 0x5DC);
    ZONE(6, 0x5B4, 0x584, 0x5B8, 0x610, 0x584, 0x614, 0x5C4, 0x584, 0x5D0, 0x5C4, 0x584, 0x5DC);
    ZONE(7, 0x5BC, 0x584, 0x5C0, 0x618, 0x584, 0x61C, 0x5C4, 0x584, 0x5D0, 0x5C4, 0x584, 0x5DC);
    func_8000C314(self + 0x9380, (const char *)0x800F6554u);
    B(self + 0x93A3) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F6568u);
    B(self + 0x93A4) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F6570u);
    B(self + 0x93A5) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F6578u);
    for (uint8_t i = 0; i != 3; i++)
        H(self + 0x93A6 + i * 2) = 0;
}
