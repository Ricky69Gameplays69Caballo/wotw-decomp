// CManager constructor (0x800292E8): builds the embedded members (+0x500, four players of 0xB400 bytes from +0x520,
// four 0x38-byte slots from +0x2D520), points +0x51C at the settings block (0x801A5B48), allocates and constructs
// every subsystem (pads +0x4FC, +0x50C, +0x510, the front-end text pages +0x514 with twelve 0x2C-byte lines, front end
// +0x518, +0x2D890, sound +0x2D894, camera +0x2D878 with four default zooms, scenery +0x2D87C with 14 cleared light
// slots, event queue +0x2D884, sfx +0x2D888, +0x2D88C, the object list +0x2D898) and clears the round state words.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))

extern "C" {
void func_8000916C(uint32_t p);
void func_800E481C(uint32_t p);
void func_80047E2C(uint32_t p);
uint32_t func_800C6F38(uint32_t size);                          // operator new
uint32_t func_800062B0(uint32_t p);
uint32_t func_80007540(uint32_t p);
void func_8001009C(uint32_t p);
uint32_t func_800144BC(uint32_t p);
uint32_t func_80009D54(uint32_t p);
uint32_t func_8007A92C(uint32_t p);
uint32_t func_800034A0(uint32_t p);
uint32_t func_80055614(uint32_t p);
uint32_t func_8005F33C(uint32_t p);
void func_8000A074(uint32_t p);

uint8_t *func_800292E8(uint8_t *self) {
    uint32_t s = (uint32_t)self, hi = s + 0x30000;
    func_8000916C(s + 0x500);
    for (int i = 0; i < 4; i++)
        func_800E481C(s + 0x520 + i * 0xB400);
    for (int i = 0; i < 4; i++)
        func_80047E2C(s + 0x2D520 + i * 0x38);
    W(s + 0x51C) = 0x801A5B48u;
    W(s + 0x4FC) = func_800062B0(func_800C6F38(0x1C));
    W(s + 0x50C) = func_800C6F38(1);
    W(s + 0x510) = func_80007540(func_800C6F38(0xB0));
    uint32_t text = func_800C6F38(0x2F8C);
    for (int i = 0; i < 6; i++)
        func_8001009C(text + 0x1B54 + i * 0x2C);
    for (int i = 0; i < 6; i++)
        func_8001009C(text + 0x2E84 + i * 0x2C);
    W(s + 0x514) = text;
    W(s + 0x518) = func_800144BC(func_800C6F38(0x5E4));
    W(hi - 0x2770) = func_80009D54(func_800C6F38(0x20));
    W(hi - 0x276C) = func_8007A92C(func_800C6F38(0x78));
    uint32_t cam = func_800C6F38(0x334);
    float zoom = F(0x800F26A8u);
    W(hi - 0x2788) = cam;
    F(cam + 0x2AC) = zoom;
    F(cam + 0x2E8) = zoom;
    F(cam + 0x2D4) = zoom;
    F(cam + 0x2C0) = zoom;
    uint32_t env = func_800C6F38(0x599D4);
    for (int i = 0; i < 14; i++) {
        W(env + i * 0x1A0 + 0x180) = 0;
        W(env + i * 0x1A0 + 0x184) = 0;
    }
    W(hi - 0x2784) = env;
    W(hi - 0x2780) = 0;
    W(hi - 0x277C) = func_800034A0(func_800C6F38(0x1BC));
    W(hi - 0x2778) = func_80055614(func_800C6F38(0xE8));
    W(hi - 0x2774) = func_8005F33C(func_800C6F38(0xA1C));
    uint32_t list = func_800C6F38(0xC);
    func_8000A074(list);
    W(hi - 0x2720) = 0;
    W(list + 8) = 0x801908C8u;
    W(hi - 0x2768) = list;
    W(hi - 0x2734) = 1;
    W(hi - 0x274C) = 1;
    static const uint16_t zero[] = {0x2764, 0x2760, 0x275C, 0x2754, 0x2750, 0x2748, 0x2744, 0x2740, 0x273C, 0x2738,
                                    0x2728, 0x2724, 0x271C};
    for (unsigned i = 0; i < sizeof(zero) / sizeof(zero[0]); i++)
        W(hi - zero[i]) = 0;
    return self;
}
}
