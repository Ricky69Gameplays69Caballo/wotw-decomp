// Front-end two-player setup screen init (0x80028078): base init (0x80014460), the two player panels (+0x20 /
// +0x910) attached through the screen's vtable (+0x1C, slot +0x50), the two caption lines (strings 0x71 / 0x72), then
// per player: reset the panel (0x80012AD0), clear its ready flag (+0x20CC) and the front end's selection byte
// (+0x564, 0x17 bytes per player), reset the cursor widget (+0x2088, vtable +0x70) and the panel's character
// (0x80012AC0 with front end byte +0x56B), reset the preview widget (+0x1200, vtable +0x70); clears the state words,
// sets the four visibility flags, builds the prompt (0x80011420) and places each cursor beside its panel (offset
// 0x800F262C when settings +0xA8 is set, else 0x800F2630 from the panel's x).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_80014460(void *self);
void func_8001083C(uint32_t line, int id);
void func_80012AD0(uint32_t panel, int a);
void func_80012AC0(uint32_t panel, int c);
void func_80011420(uint32_t prompt, int a, int b);

static inline void vcall0(uint32_t obj, uint32_t vt) {
    ((void (*)(uint32_t))W(vt + 0x24))(obj + H(vt + 0x20));
}

void func_80028078(uint8_t *self) {
    uint32_t s = (uint32_t)self;
    func_80014460(self);
    uint32_t vt = W(s + 0x1C);
    W(s + 0x18) = 1;
    ((void (*)(uint32_t, uint32_t, int))W(vt + 0x54))(s + H(vt + 0x50), s + 0x20, 0);
    vt = W(s + 0x1C);
    ((void (*)(uint32_t, uint32_t, int))W(vt + 0x54))(s + H(vt + 0x50), s + 0x910, 1);
    func_8001083C(s + 0x32C8, 0x71);
    W(s + 0x330C) = 1;
    func_8001083C(s + 0x3354, 0x72);
    W(s + 0x3398) = 1;
    W(s + 0x3424) = 0;
    for (int k = 0; k < 2; k++) {
        uint32_t panel = s + 0x20 + k * 0x8F0, cursor = s + 0x2088 + k * 0x2BC, preview = s + 0x1200 + k * 0x740;
        func_80012AD0(panel, 0);
        W(cursor + 0x44) = 0;
        B(W(MGR + 0x518) + 0x564 + k * 0x17) = 0;
        vcall0(cursor, W(cursor + 0x70));
        func_80012AC0(panel, B(W(MGR + 0x518) + 0x56B + k * 0x17));
        vcall0(preview, W(preview + 0x70));
    }
    W(s + 0x2084) = 0;
    W(s + 0x64) = 0;
    W(s + 0x954) = 0;
    W(s + 0x2080) = 0;
    W(s + 0x2D48) = 1;
    W(s + 0x2644) = 1;
    W(s + 0x26E4) = 1;
    W(s + 0x2784) = 1;
    func_80011420(s + 0x346C, 0x4A, 0x4B);
    float near_off = F(0x800F262Cu), far_off = F(0x800F2630u);
    for (uint8_t i = 0; i != 2; i++) {
        W(s + 0x1244 + i * 0x740) = 0;
        if (W(0x801A5BF0u) != 0)
            F(s + 0x20C8 + i * 0x2BC) = F(s + 0x1240 + i * 0x740) + near_off;
        else
            F(s + 0x20C8 + i * 0x2BC) = F(s + 0x60 + i * 0x8F0) + far_off;
    }
}
}
