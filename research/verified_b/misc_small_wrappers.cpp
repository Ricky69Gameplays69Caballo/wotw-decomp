// Small forwards and helpers: PSR_ReadBAD / PSR_ReadGDS argument defaults, the projected-shadow receiver alias of
// the render-list add, a two-line debug print, the 32-character name compare of a card directory entry (+8), and
// the voice pan tables (0x8018E3D0: 32-bit gains at +0x78C, 16-bit surround gains at +0x98C / +0xA8C in mode 3)
// with the 64-voice reset (0x80243580).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define SH(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SDA(x) W(0x802613A0u - (x))
#define PAN 0x8018E3D0u
#define VOICES 0x80243580u

extern "C" {
uint32_t func_800AE230(uint32_t a, uint32_t b, int c);
uint32_t func_800B2958(uint32_t a, uint32_t b, uint32_t c, int d);
uint32_t func_800B8B68(uint32_t a, uint32_t b);
int func_8008254C(const char *fmt, ...);

uint32_t func_800AE250(uint32_t a, uint32_t b) {
    return func_800AE230(a, b, 0);
}

uint32_t func_800B269C(uint32_t a, uint32_t b) {
    return func_800B2958(a, b, 0, 0);
}

uint32_t func_800B26C4(uint32_t a, uint32_t b, uint32_t c) {
    return func_800B2958(a, b, c, 0);
}

uint32_t func_800B6D8C(uint32_t a, uint32_t b) {
    return func_800B8B68(a, b);
}

void func_800BF4C4(const char *fmt, uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f, uint32_t g) {
    func_8008254C(fmt, a, b, c, d, e, f, g);
    func_8008254C((const char *)0x800F8ABCu);
}

int func_800A0F1C(const char *entry, const char *name) {
    const char *p = entry + 8;
    for (int n = 0x20; --n >= 0;) {
        signed char a = *p++, b = *name++;
        if (a != b)
            return 0;
        if (b == 0)
            return 1;
    }
    return *name == 0;
}

void func_800CDAD4(uint8_t *voice) {
    uint32_t v = (uint32_t)voice;
    uint32_t l = W(v + 0x14), r = W(v + 0x18), il = 0x7F - l, ir = 0x7F - r;
    if (SDA(0x7500) == 3) {
        W(v + 0x20) = H(PAN + 0x98C + l * 2);
        W(v + 0x24) = H(PAN + 0x98C + il * 2);
        W(v + 0x28) = H(PAN + 0x98C + ir * 2);
        W(v + 0x2C) = H(PAN + 0x98C + r * 2);
        W(v + 0x30) = H(PAN + 0xA8C + il * 2);
        W(v + 0x34) = H(PAN + 0xA8C + l * 2);
        return;
    }
    W(v + 0x20) = W(PAN + 0x78C + l * 4);
    W(v + 0x24) = W(PAN + 0x78C + il * 4);
    W(v + 0x28) = W(PAN + 0x78C + ir * 4);
    W(v + 0x2C) = W(PAN + 0x78C + r * 4);
}

void func_800CDB90(void) {
    for (int i = 0; i < 0x40; i++) {
        uint32_t v = VOICES + i * 0x60;
        W(v + 4) = 0x50000000u;
        W(v + 8) = 0;
        W(v + 0xC) = (uint32_t)-0x3C0;
        W(v + 0x10) = (uint32_t)-0x3C0;
        W(v + 0x1C) = 0;
        W(v + 0x14) = 0x40;
        W(v + 0x18) = 0x7F;
        for (int k = 0x5C; k >= 0x38; k -= 4)
            SH(v + k) = 0;
        func_800CDAD4((uint8_t *)v);
    }
    SDA(0x7508) = 0;
    SDA(0x7504) = 0;
    SDA(0x7500) = 1;
}
}
