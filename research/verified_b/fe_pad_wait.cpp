// Front-end "press a button" states (0x80027E1C..0x80028070): poll the four pads (0x8000650C on the pad manager
// +0x4FC) for a press (1, accept: play sound 0x13 and leave via 0x80027ED0) or a cancel-style press (2: play the
// sound and clear +0x20); leaving clears the front end's +0x5D0 and posts event 0x102; the setup of the title text
// (strings 0xE0 / 0xE1, colour 0x800F25F4); and a state that always returns 0xD.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F0000u + (off))

extern "C" {
int func_8000650C(uint32_t pads, int kind, int pad);
void func_8007AAAC(uint32_t snd, int id);
void func_80003604(uint32_t q, int ev, int a, int b);
uint32_t func_8000FFD4(int id);
void func_8000AF7C(uint32_t text, const char *font);
void func_8000AF6C(uint32_t text, int on);
void func_8000AF74(uint32_t text, float scale);
void func_800B44EC(int a, int b, void *colour, float x0, float x1, float y0, float y1);
void func_8000B91C(uint32_t line, uint32_t fmt, ...);

void func_80027ED0(uint8_t *self) {
    uint32_t m = MGR;
    W(W(m + 0x518) + 0x5D0) = 0;
    func_80003604(W(m + 0x2D884), 0x102, 3, 0);
}

int func_80027E1C(uint8_t *self) {
    for (int pad = 0; pad <= 3; pad++) {
        int hit = func_8000650C(W(MGR + 0x4FC), 1, pad);
        if (hit != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            func_80027ED0(self);
            return 4;
        }
        if (func_8000650C(W(MGR + 0x4FC), 2, pad) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            W((uint32_t)self + 0x20) = hit;
        }
    }
    return 0xD;
}

void func_80027F58(uint8_t *self) {
    uint32_t colour[4];
    volatile uint32_t *c = colour;
    c[0] = W(0x800F25F4u);
    c[2] = W(0x800F25FCu);
    c[3] = W(0x800F2600u);
    c[1] = W(0x800F25F8u);
    uint32_t top = func_8000FFD4(0xE0);
    uint32_t bottom = func_8000FFD4(0xE1);
    func_8000AF7C(W(MGR + 0x514), (const char *)0x80173E48u);
    func_8000AF6C(W(MGR + 0x514), 1);
    func_8000AF74(W(MGR + 0x514), K(0x2604));
    float x = K(0x2608), y = K(0x260C);
    func_800B44EC(0, 0, colour, x, x, y, y);
    func_8000B91C(W(MGR + 0x514) + 0x91C, top, (double)K(0x2610), (double)K(0x2614));
    func_8000B91C(W(MGR + 0x514) + 0x91C, bottom, (double)K(0x2610), (double)K(0x2618));
}

int func_80028070(void) {
    return 0xD;
}
}
