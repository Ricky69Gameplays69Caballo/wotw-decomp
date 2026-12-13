// GameCube pad subclass (CONT_Main, 0x800069D0..0x80006C2C): constructor (base 0x80006238, vtable 0x80190788, channel
// mask +0x168, rumble / stick state), channel binding (initialises PAD once via 0x80099AD4 / flag 0x800FC1C0, picks
// the channel bit and resets through vtable slots +0x30 / +0x18), the default button layout, and the per-frame
// PADRead of all four channels (status 0x80246700) that resets disconnected ones and clamps the sticks.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define UH(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SB(a) (*(volatile int8_t *)(uint32_t)(a))
#define PAD_STATUS 0x80246700u

extern "C" {
void func_80006238(uint32_t pad);
void func_80099AD4(void);
void func_80099C24(uint32_t status);
void func_800998B0(uint32_t mask);
void func_80098F2C(uint32_t status);

uint8_t *func_800069D0(uint8_t *pad) {
    uint32_t p = (uint32_t)pad;
    func_80006238(p);
    W(p + 0xE4) = 0x80190788u;
    W(p) = 0xFFFFFFFF;
    W(p + 0x168) = 0;
    B(p + 0xE9) = 0;
    B(p + 0xE8) = 0;
    for (int k = 0; k < 4; k++)
        B(p + 0xED - k) = 0;
    B(p + 0x17C) = 0;
    W(p + 0x170) = 0;
    W(p + 0x174) = 0;
    W(p + 0x16C) = 0;
    W(p + 0x178) = 0;
    return pad;
}

int func_80006A6C(uint8_t *pad, int chan) {
    uint32_t p = (uint32_t)pad;
    if (W(0x800FC1C0u) == 0) {
        func_80099AD4();
        W(0x800FC1C0u) = 1;
    }
    W(p) = chan;
    switch (chan) {
    case 0: W(p + 0x168) = 0x80000000u; break;
    case 1: W(p + 0x168) = 0x40000000u; break;
    case 2: W(p + 0x168) = 0x20000000u; break;
    case 3: W(p + 0x168) = 0x10000000u; break;
    }
    uint32_t vt = W(p + 0xE4);
    ((void (*)(uint32_t))W(vt + 0x34))(p + H(vt + 0x30));
    vt = W(p + 0xE4);
    ((void (*)(uint32_t))W(vt + 0x1C))(p + H(vt + 0x18));
    return 1;
}

void func_80006B38(uint8_t *pad) {
    uint32_t p = (uint32_t)pad;
    for (int i = 0; i < 0x1E; i++) {
        UH(p + 4 + i * 2) = 0;
        W(p + 0x40 + i * 4) = 0xFFFFFFFF;
        W(p + 0xF0 + i * 4) = 0xFFFFFFFF;
    }
    UH(p + 0x1C) = 0x400;
    W(p + 0x154) = 3;
    UH(p + 0x1E) = 0x800;
    UH(p + 0x22) = 0x1000;
    UH(p + 0x28) = 0x200;
    UH(p + 0x2E) = 0x100;
    UH(p + 0x38) = 1;
    UH(p + 0x3A) = 2;
    UH(p + 0x3C) = 8;
    UH(p + 0x3E) = 4;
    W(p + 0x148) = 0;
    W(p + 0x14C) = 1;
    W(p + 0x150) = 2;
    UH(p + 4) = 0x1000;
    UH(p + 6) = 0x100;
    UH(p + 8) = 0x200;
    UH(p + 0xA) = 1;
    UH(p + 0xC) = 2;
    UH(p + 0xE) = 8;
    UH(p + 0x10) = 4;
    UH(p + 0x12) = 0x100;
    UH(p + 0x14) = 0x800;
    UH(p + 0x16) = 0x100;
    UH(p + 0x18) = 0x200;
    UH(p + 0x1A) = 0x100;
    UH(p + 0x20) = 0x200;
    UH(p + 0x24) = 0x100;
    UH(p + 0x26) = 0x100;
    UH(p + 0x2A) = 0x100;
    UH(p + 0x2C) = 0x100;
}

void func_80006C2C(void) {
    func_80099C24(PAD_STATUS);
    uint32_t mask = 0;
    for (int k = 0; k < 4; k++)
        if (SB(PAD_STATUS + 0xA + k * 0xC) == -1)
            mask |= 0x80000000u >> k;
    if (mask != 0)
        func_800998B0(mask);
    func_80098F2C(PAD_STATUS);
}
}
