// Dolphin AX AXVPB.c: __AXVPBInit (0x800CC860, func_800CC860). Sets the DSP cycle budget (bus clock / 400), clears the DSP
// PB, ITD-pointer and ITD-buffer areas and the 64 user voices (0x22C bytes each at 0x8023AA80), links each DSP PB to the next
// (the last one terminates the list), points every voice at its PB, ITD pointer block and buffer, and pushes it on the free
// stack (0x800CA2B4). Finally the PB area is flushed.
#include <stdint.h>
extern "C" {

void func_80089D20(void *addr, uint32_t len);   // DCFlushRange
void func_800CA2B4(uint8_t *vpb);               // __AXPushFreeStack

#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define BASE ((uint8_t *)0x80231D80u)

static inline void zero(uint8_t *p, uint32_t blocks) {
    uint32_t *w = (uint32_t *)p;
    do {
        w[0] = 0; w[1] = 0; w[2] = 0; w[3] = 0;
        w[4] = 0; w[5] = 0; w[6] = 0; w[7] = 0;
        w += 8;
    } while (--blocks);
}

void func_800CC860(void) {
    uint32_t i;
    uint8_t *pb, *itdp, *itd, *v;

    SDA(0x7528) = *(volatile uint32_t *)0x800000F8u / 400;
    SDA(0x7524) = 0;
    zero(BASE, 0x1E8);
    zero(BASE + 0x3D00, 0x80);
    zero(BASE + 0x8D00, 0x458);
    pb = BASE;
    itdp = BASE + 0x3D00;
    itd = BASE + 0x4D00;
    v = BASE + 0x8D00;
    for (i = 0; i < 0x40; i++) {
        uint32_t next;
        W(v, 0x18) = i;
        W(v, 0x30) = (uint32_t)(v + 0x34);
        W(v, 0x134) = (uint32_t)itdp;
        H(v, 0x146) = 0;
        H(v, 0x16E) = 0;
        W(v, 0x1C) = 0xA4;
        W(v, 0x28) = 0;
        W(v, 0x24) = 0;
        W(v, 0x30) = (uint32_t)(v + 0x34);
        H(v, 0x184) = 0;
        H(v, 0x182) = 0;
        H(v, 0x180) = 0;
        H(v, 0x17E) = 0;
        H(v, 0x17C) = 0;
        H(v, 0x1F2) = 0;
        if (i == 0x3F) {
            H(pb, 2) = 0;
            H(pb, 0) = 0;
            H(v, 0x13A) = 0;
            H(v, 0x138) = 0;
        } else {
            next = (uint32_t)(pb + 0xF4);
            H(v, 0x138) = next >> 16;
            H(v, 0x13A) = next;
            H(pb, 0) = next >> 16;
            H(pb, 2) = next;
        }
        H(v, 0x13C) = (uint32_t)pb >> 16;
        H(v, 0x13E) = (uint32_t)pb;
        H(pb, 4) = (uint32_t)pb >> 16;
        H(pb, 6) = (uint32_t)pb;
        H(v, 0x170) = (uint32_t)itdp >> 16;
        H(v, 0x172) = (uint32_t)itdp;
        H(pb, 0x38) = (uint32_t)itdp >> 16;
        H(pb, 0x3A) = (uint32_t)itdp;
        H(v, 0x186) = (uint32_t)itd >> 16;
        H(v, 0x188) = (uint32_t)itd;
        H(pb, 0x4E) = (uint32_t)itd >> 16;
        H(pb, 0x50) = (uint32_t)itd;
        W(v, 0xC) = 1;
        func_800CA2B4(v);
        pb += 0xF4;
        itdp += 0x40;
        itd += 0x100;
        v += 0x22C;
    }
    func_80089D20(BASE, 0x3D00);
}
}
