// Screen fade (DUN_Fade, 0x80009D54..0x80009F3C): +0xC alpha, +0x10 signed step, +0x14 held black, +0x18 running,
// +0x1C visible; constructor / reset, the full-screen quad draw (0x800B44EC with the fade colour at +0), fade in /
// fade out starts, the per-frame step that posts event 0x101 when it completes, and the alpha getter. Also the
// CFonts property setters at 0x8000AF6C..0x8000AFAC (size, scale and colour of the three text styles).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define UH(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SB(a) (*(volatile int8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_800B44EC(int a, int b, void *colour, float x0, float x1, float y0, float y1);
void func_80003604(uint32_t q, int ev, int a, int b);

uint8_t *func_80009D54(uint8_t *fade) {
    uint32_t f = (uint32_t)fade;
    W(f + 0x18) = 0;
    W(f + 0xC) = 0;
    W(f) = 0;
    W(f + 4) = 0;
    W(f + 8) = 0;
    W(f + 0x14) = 0;
    W(f + 0x1C) = 0;
    return fade;
}

void func_80009D7C(uint8_t *fade) {
    uint32_t f = (uint32_t)fade;
    W(f + 0x18) = 0;
    W(f + 0xC) = 0;
    W(f) = 0;
    W(f + 4) = 0;
    W(f + 8) = 0;
}

void func_80009D98(uint8_t *fade) {
    uint32_t f = (uint32_t)fade;
    if (W(f + 0x14) != 0) {
        float a = F(0x800EF0A4u), b = F(0x800EF0A8u);
        W(f + 0xC) = 0x80;
        func_800B44EC(0, 0, fade, a, a, b, b);
    } else if (W(f + 0x1C) != 0) {
        float a = F(0x800EF0A4u), b = F(0x800EF0A8u);
        func_800B44EC(0, 0, fade, a, a, b, b);
    }
}

void func_80009E28(uint8_t *fade, uint8_t step) {
    B((uint32_t)fade + 0x10) = step;
}

void func_80009E30(uint8_t *fade) {
    uint32_t f = (uint32_t)fade;
    W(f + 0x1C) = 1;
    W(f + 0xC) = 0;
    B(f + 0x10) = 8;
    W(f + 0x14) = 0;
    W(f + 0x18) = 1;
}

void func_80009E54(uint8_t *fade) {
    uint32_t f = (uint32_t)fade;
    W(f + 0x1C) = 1;
    W(f + 0x14) = 0;
    W(f + 0xC) = 0x80;
    B(f + 0x10) = 0xF8;
    W(f + 0x18) = 1;
}

void func_80009E7C(uint8_t *fade) {
    uint32_t f = (uint32_t)fade;
    if (W(f + 0x18) == 0)
        return;
    uint32_t a = W(f + 0xC) + SB(f + 0x10);
    W(f + 0xC) = a;
    if (a > 0x7F) {
        W(f + 0x1C) = 0;
        W(f + 0xC) = 0x80;
        W(f + 0x14) = 1;
        W(f + 0x18) = 0;
        func_80003604(W(MGR + 0x2D884), 0x101, 0, 0);
    }
    if (W(f + 0xC) == 0) {
        W(f + 0x18) = 0;
        W(f + 0x1C) = 0;
        func_80003604(W(MGR + 0x2D884), 0x101, 0, 0);
    }
}

uint32_t func_80009F3C(uint8_t *fade) {
    return W((uint32_t)fade + 0xC);
}

void func_8000AF6C(uint8_t *fonts, uint16_t v) { UH((uint32_t)fonts + 0x928) = v; }
void func_8000AF74(uint8_t *fonts, float v) { F((uint32_t)fonts + 0x920) = v; }
void func_8000AF7C(uint8_t *fonts, uint32_t v) { W((uint32_t)fonts + 0x924) = v; }
void func_8000AF84(uint8_t *fonts, uint16_t v) { UH((uint32_t)fonts + 0x2574) = v; }
void func_8000AF8C(uint8_t *fonts, float v) { F((uint32_t)fonts + 0x256C) = v; }
void func_8000AF94(uint8_t *fonts, uint32_t v) { W((uint32_t)fonts + 0x2570) = v; }
void func_8000AF9C(uint8_t *fonts, uint16_t v) { UH((uint32_t)fonts + 0x1244) = v; }
void func_8000AFA4(uint8_t *fonts, float v) { F((uint32_t)fonts + 0x123C) = v; }
void func_8000AFAC(uint8_t *fonts, uint32_t v) { W((uint32_t)fonts + 0x1240) = v; }
}
