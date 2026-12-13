// Dolphin SDK vi.c (0x80097A98..0x80097F5C): VIWaitForRetrace (sleeps on the retrace queue until the retrace count
// changes), setFbbRegs (top / bottom field frame-buffer addresses -- and the right-eye pair in 3D mode -- from the
// horizontal/vertical record: start + x offset + panning line * stride, swapped for odd positions, shifted down 5
// bits with the XOF flag when any address is above 16 MB; written to the shadow registers with their changed bits)
// and setVerticalRegs (pre / post blanking for both fields adjusted for the display position and size, all-black
// output folds the active lines into the blanking).
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define retraceCount SDA(0x7824)
#define changedHi SDA(0x77F8)
#define changedLo SDA(0x77F4)
#define SHADOW 0x801EF5D8u
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
int func_8008B060(void);
int func_8008B088(int level);
void func_8008DDC0(uint32_t queue);   // OSSleepThread

void func_80097A98(void) {   // VIWaitForRetrace
    int level = func_8008B060();
    uint32_t start = retraceCount;
    do {
        func_8008DDC0(0x80259B84u);
    } while (start == retraceCount);
    func_8008B088(level);
}

static inline void mark(uint32_t bits) {
    uint32_t lo = changedLo;
    uint32_t hi = changedHi | bits;
    changedLo = lo;
    changedHi = hi;
}

static inline void field_pair(uint32_t hv, uint32_t base, volatile uint32_t *top, volatile uint32_t *bot) {
    uint32_t shift = B(hv + 0x2C) << 5;
    *top = W(hv + base) + (((uint32_t)H(hv + 0x16) << 1) & ~0x1Fu) + shift * H(hv + 0xE);
    *bot = W(hv + 0x20) == 0 ? *top : *top + shift;
    if (H(hv + 0xA) % 2 == 1) {
        uint32_t t = *top;
        *top = *bot;
        *bot = t;
    }
    *top = *top & 0x3FFFFFFF;
    *bot = *bot & 0x3FFFFFFF;
}

void func_80097AEC(uint32_t hv, volatile uint32_t *tfbb, volatile uint32_t *bfbb, volatile uint32_t *rtfbb,
                   volatile uint32_t *rbfbb) {   // setFbbRegs
    field_pair(hv, 0x30, tfbb, bfbb);
    if (W(hv + 0x44) != 0)
        field_pair(hv, 0x48, rtfbb, rbfbb);
    uint32_t xof = (*tfbb >= 0x1000000 || *bfbb >= 0x1000000 || *rtfbb >= 0x1000000 || *rbfbb >= 0x1000000) ? 1 : 0;
    if (xof) {
        *tfbb = *tfbb >> 5;
        *bfbb = *bfbb >> 5;
        *rtfbb = *rtfbb >> 5;
        *rbfbb = *rbfbb >> 5;
    }
    H(SHADOW + 0x1E) = (uint16_t)*tfbb;
    mark(0x10000);
    H(SHADOW + 0x1C) = (uint16_t)((*tfbb >> 16) | (B(hv + 0x3C) << 8) | (xof << 12));
    mark(0x20000);
    H(SHADOW + 0x26) = (uint16_t)*bfbb;
    mark(0x1000);
    H(SHADOW + 0x24) = (uint16_t)(*bfbb >> 16);
    mark(0x2000);
    if (W(hv + 0x44) != 0) {
        H(SHADOW + 0x22) = (uint16_t)*rtfbb;
        mark(0x4000);
        H(SHADOW + 0x20) = (uint16_t)(*rtfbb >> 16);
        mark(0x8000);
        H(SHADOW + 0x2A) = (uint16_t)*rbfbb;
        mark(0x400);
        H(SHADOW + 0x28) = (uint16_t)(*rbfbb >> 16);
        mark(0x800);
    }
}

void func_80097DC0(uint32_t dispPosY, uint32_t dispSizeY, uint32_t equ, uint32_t acv, uint32_t prbOdd,
                   uint32_t prbEven, uint32_t psbOdd, uint32_t psbEven, uint32_t black) {   // setVerticalRegs
    uint32_t divider, mult;
    if (H(SHADOW + 0x6C) & 1) {
        divider = 1;
        mult = 2;
    } else {
        divider = 2;
        mult = 1;
    }
    uint32_t pos = dispPosY & 0xFFFF;
    uint32_t top = (mult & 0xFFFF) * pos;
    uint32_t bottom = (mult & 0xFFFF) * ((divider & 0xFFFF) * (acv & 0xFFFF) - (dispSizeY & 0xFFFF) - pos);
    uint32_t prbO, psbO, prbE, psbE;
    if ((int32_t)pos % 2 == 0) {
        prbO = prbOdd + top;
        psbO = psbOdd + bottom;
        prbE = prbEven + top;
        psbE = psbEven + bottom;
    } else {
        prbO = prbEven + top;
        psbO = psbEven + bottom;
        prbE = prbOdd + top;
        psbE = psbOdd + bottom;
    }
    uint32_t actual = (uint32_t)((int32_t)(dispSizeY & 0xFFFF) / (int32_t)(divider & 0xFFFF)) & 0xFFFF;
    if (black != 0) {
        prbO += actual * 2 - 2;
        prbE += actual * 2 - 2;
        actual = 0;
        psbO += 2;
        psbE += 2;
    }
    H(SHADOW + 0) = (uint16_t)((equ & 0xFF) | ((actual << 4) & 0xFFFF0));
    mark(0x80000000u);
    H(SHADOW + 0xE) = (uint16_t)prbO;
    mark(0x01000000u);
    H(SHADOW + 0xC) = (uint16_t)psbO;
    mark(0x02000000u);
    H(SHADOW + 0x12) = (uint16_t)prbE;
    mark(0x00400000u);
    H(SHADOW + 0x10) = (uint16_t)psbE;
    mark(0x00800000u);
}
}
