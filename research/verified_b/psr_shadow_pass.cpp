// PSR object / shadow pass (0x800BA0BC). Draws layers 2 and 3; then, unless shadows are enabled (0x8018896C) and
// layer 2 produced any (0x800B82E4), it restores the default state (0x800A558C, cull mode from 0x800B82F8, z mode).
// With a shadow layer that requests a read-back (flag 0x100 of 0x800BBCD0(0)), it reads the EFB alpha over the
// screen size (0x800B65EC) pixel by pixel (0x800A5AAC) and writes it back as grey (0x800A5AD0), then flushes the
// shadow buffer (0x801F7D60); other shadow layers go through 0x800BA20C.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))

extern "C" {
void func_800B8F04(int layer);
int func_800B82E4(int layer);
void func_800A558C(int a);
uint32_t func_800B82F8(void);
void func_800A8388(int a, uint32_t b);
void func_800AA6D8(int a, int b, int c);                        // GXSetZMode
uint8_t *func_800B65EC(void);
uint16_t *func_800BBCD0(int a);
void func_800A58E4(void);
void func_800A59BC(int a);
void func_800A599C(int a);
void func_800A5A50(int a, int b);
void func_800A5AAC(uint16_t x, uint16_t y, uint32_t *colour);    // GXPeekARGB
void func_800A5AD0(uint16_t x, uint16_t y, uint32_t colour);     // GXPokeARGB
void func_80089D50(void *addr, uint32_t len);                   // DCStoreRange
void func_800BA20C(void);
}

extern "C" void func_800BA0BC(void) {
    uint32_t pixel;
    func_800B8F04(2);
    func_800B8F04(3);
    if (W(0x8018896Cu) == 0 || func_800B82E4(2) == 0) {
        func_800A558C(1);
        func_800A8388(0, func_800B82F8());
        func_800AA6D8(1, 3, 1);
        return;
    }
    uint32_t w = H(func_800B65EC() + 4);
    uint32_t h = H(func_800B65EC() + 6);
    if (!(*func_800BBCD0(0) & 0x100)) {
        func_800BA20C();
        return;
    }
    func_800A58E4();
    uint32_t n = w * h;
    func_800A59BC(1);
    func_800A599C(2);
    func_800A5A50(0, 0);
    for (uint32_t y = 0; y < h; y++) {
        for (uint32_t x = 0; x < w; x++) {
            func_800A5AAC((uint16_t)x, (uint16_t)y, &pixel);
            uint32_t c = *(volatile uint8_t *)&pixel;
            *(volatile uint32_t *)&pixel = c;
            func_800A5AD0((uint16_t)x, (uint16_t)y, (c << 16) | (c << 8) | c);
        }
    }
    func_80089D50((void *)W(0x801F7D60u), n * 4);
}
