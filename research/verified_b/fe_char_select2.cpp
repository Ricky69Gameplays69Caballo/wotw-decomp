// Front end: two-team character select screen, control creation (0x80023F80). Creates and registers the four
// character grids, their name labels and marker bitmaps, the two team boxes (+0x23F0 + t * 0x2BC, team index in
// +0x2B4), the team labels (+0x4524 + t * 0x8C), the backdrop bitmap +0x42F8, the button bar +0x4398 and the hint
// label +0x463C (text 0x107).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F2000u + (off))

extern "C" {
void func_80010E74(uint8_t *label, float size);
void func_8001084C(uint8_t *label, int v);
void func_8001083C(uint8_t *label, int text);
void func_80012434(uint8_t *grid);
void func_80010700(uint8_t *bitmap, uint32_t gds, const char *shader);
void func_8001034C(uint8_t *sprite, float sx, float sy);
void func_80011420(uint8_t *control, int a, int b);
}

typedef void (*AddFn)(uint32_t self, uint8_t *control);
typedef void (*VFn)(uint32_t self);

static inline void add(uint8_t *self, uint8_t *control) {
    uint32_t vt = W(self + 0x1C);
    ((AddFn)W(vt + 0x3C))((uint32_t)self + SH(vt + 0x38), control);
}

extern "C" void func_80023F80(uint8_t *self) {
    for (uint8_t t = 0; t != 2; t++) {
        uint8_t *label = self + 0x4524 + t * 0x8C;
        for (uint8_t k = 0; k != 2; k++) {
            func_80010E74(label, K(0x498));
            func_8001084C(label, 1);
            uint8_t *grid = self + 0x20 + t * 0x11E0 + k * 0x8F0;
            W(self + 0x4578 + t * 0x8C) = 1;
            func_80012434(grid);
            W(self + 0x68 + k * 0x8F0 + t * 0x11E0) = 1;
            add(self, grid);
            add(self, self + 0x2968 + t * 0xB88 + k * 0x5C4);
            uint8_t *marker = self + 0x4078 + t * 0x140 + k * 0xA0;
            func_80010700(marker, W(MGR + 0x518) + 0x468, (const char *)0x800F2488u);
            add(self, marker);
        }
        B(self + 0x26A4 + t * 0x2BC) = t;
        add(self, self + 0x23F0 + t * 0x2BC);
    }
    func_80010700(self + 0x42F8, W(MGR + 0x518) + 0x468, (const char *)0x800F2490u);
    float x = K(0x49C);
    F(self + 0x4334) = x;
    F(self + 0x4338) = K(0x4A0);
    func_8001034C(self + 0x436C, K(0x4A4), K(0x4A4));
    func_80011420(self + 0x4398, 0x4A, 0x4B);
    F(self + 0x4678) = x;
    W(self + 0x43E0) = 0;
    F(self + 0x467C) = K(0x4A8);
    func_80010E74(self + 0x463C, K(0x4AC));
    W(self + 0x4680) = 0;
    func_8001084C(self + 0x463C, 1);
    func_8001083C(self + 0x463C, 0x107);
    static const uint16_t order[5] = {0x42F8, 0x4398, 0x463C, 0x4524, 0x45B0};
    for (int k = 0; k < 5; k++)
        add(self, self + order[k]);
    uint32_t vt = W(self + 0x1C);
    ((VFn)W(vt + 0x34))((uint32_t)self + SH(vt + 0x30));
}
