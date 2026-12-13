// Dolphin SDK vi.c (0x80098788..0x80098D80): VIFlush (merges the pending register changes into the shadow set that
// the retrace handler flushes), VISetNextFrameBuffer, VISetBlack, the beam field / half-line helpers
// (getCurrentFieldEvenOdd at 0x800989A0, VIGetCurrentLine), VIGetTvFormat, __VIDisplayPositionToXY (beam position
// -> frame-buffer coordinates for progressive / interlaced / double-strike modes) and __VIGetCurrentPosition.
#include <stdint.h>

#define VIH(off) (*(volatile uint16_t *)(0xCC002000u + (off)))
#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define Changed SDA(0x7820)
#define changeMode SDA(0x77F0)
#define CurrTiming SDA(0x77E0)
#define SHADOW 0x801EF5D8u
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
int func_8008B060(void);
int func_8008B088(int level);
void func_80097AEC(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e);   // setFbbRegs
void func_80097DC0(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f, uint32_t g, uint32_t h,
                   uint32_t black);                                                 // setVerticalRegs

void func_80098788(void) {   // VIFlush
    int level = func_8008B060();
    changeMode = changeMode | SDA(0x7800);
    SDA(0x7800) = 0;
    SDA(0x77E4) = SDA(0x77E4) | SDA(0x77F4);
    SDA(0x77E8) = SDA(0x77E8) | SDA(0x77F8);
    for (;;) {
        uint64_t mask = ((uint64_t)SDA(0x77F8) << 32) | SDA(0x77F4);
        if (mask == 0)
            break;
        int n = __builtin_clzll(mask);
        H(SHADOW + 0x78 + n * 2) = H(SHADOW + n * 2);
        uint64_t left = (((uint64_t)SDA(0x77F8) << 32) | SDA(0x77F4)) & ~(1ull << (63 - n));
        SDA(0x77F4) = (uint32_t)left;
        SDA(0x77F8) = (uint32_t)(left >> 32);
    }
    Changed = 1;
    SDA(0x77D8) = W(SHADOW + 0x120);
    func_8008B088(level);
}

void func_800988B8(uint32_t fb) {   // VISetNextFrameBuffer
    int level = func_8008B060();
    W(SHADOW + 0x120) = fb;
    SDA(0x77D0) = 1;
    func_80097AEC(SHADOW + 0xF0, SHADOW + 0x124, SHADOW + 0x128, SHADOW + 0x13C, SHADOW + 0x140);
    func_8008B088(level);
}

void func_80098924(uint32_t black) {   // VISetBlack
    int level = func_8008B060();
    W(SHADOW + 0x130) = black;
    uint32_t t = W(SHADOW + 0x144);
    func_80097DC0(H(SHADOW + 0xFA), H(SHADOW + 0xF6), B(t), H(t + 2), H(t + 4), H(t + 6), H(t + 8), H(t + 0xA),
                  W(SHADOW + 0x130));
    func_8008B088(level);
}

static inline uint32_t beam(uint32_t *hct) {
    uint32_t v = VIH(0x2C) & 0x7FF, prev, h;
    do {
        prev = v;
        v = VIH(0x2C) & 0x7FF;
        h = VIH(0x2E) & 0x7FF;
    } while (prev != v);
    *hct = h;
    return v;
}

uint32_t func_800989A0(void) {   // getCurrentFieldEvenOdd
    uint32_t h;
    uint32_t v = beam(&h);
    uint32_t tm = CurrTiming;
    uint32_t half = (v - 1) * 2 + (h - 1) / H(tm + 0x1A);
    return half < H(tm + 0x18) ? 1 : 0;
}

uint32_t func_80098A08(void) {   // VIGetCurrentLine
    uint32_t tm = CurrTiming;
    int level = func_8008B060();
    uint32_t h;
    uint32_t v = beam(&h);
    uint32_t half = (v - 1) * 2 + (h - 1) / H(CurrTiming + 0x1A);
    func_8008B088(level);
    if (half >= H(tm + 0x18))
        half -= H(tm + 0x18);
    return half >> 1;
}

uint32_t func_80098AA0(void) {   // VIGetTvFormat
    int level = func_8008B060();
    uint32_t m = SDA(0x77DC), r = 0;
    switch (m) {
    case 0:
    case 3:
    case 6:
        r = 0;
        break;
    case 1:
    case 4:
        r = 1;
        break;
    case 2:
    case 5:
        r = m;
        break;
    }
    func_8008B088(level);
    return r;
}

void func_80098B08(uint32_t hct, uint32_t vct, int16_t *x, int16_t *y) {   // __VIDisplayPositionToXY
    uint32_t tm = CurrTiming;
    uint32_t half = (vct - 1) * 2 + (hct - 1) / H(tm + 0x1A);
    uint32_t mode = W(0x801EF6C8u + 0x24);
    if (mode == 0) {
        uint32_t lines = H(tm + 0x18);
        uint32_t a = B(tm) * 3;
        if (half < lines) {
            uint32_t prb = H(tm + 4);
            if (half < prb + a)
                *y = -1;
            else if (half >= lines - H(tm + 8))
                *y = -1;
            else
                *y = (int16_t)((half - a - prb) & ~1u);
        } else {
            half -= lines;
            uint32_t prb = H(tm + 6);
            if (half < prb + a)
                *y = -1;
            else if (half >= lines - H(tm + 0xA))
                *y = -1;
            else
                *y = (int16_t)(((half - a - prb) & ~1u) + 1);
        }
    } else if (mode == 1) {
        uint32_t lines = H(tm + 0x18);
        if (half >= lines)
            half -= lines;
        uint32_t a = B(tm) * 3;
        uint32_t prb = H(tm + 4);
        if (half < prb + a)
            *y = -1;
        else if (half >= lines - H(tm + 8))
            *y = -1;
        else
            *y = (int16_t)((half - a - prb) & ~1u);
    } else if (mode == 2) {
        uint32_t lines = H(tm + 0x18);
        uint32_t a = B(tm) * 3;
        if (half < lines) {
            uint32_t prb = H(tm + 4);
            if (half < prb + a)
                *y = -1;
            else if (half >= lines - H(tm + 8))
                *y = -1;
            else
                *y = (int16_t)(half - a - prb);
        } else {
            half -= lines;
            uint32_t prb = H(tm + 6);
            if (half < prb + a)
                *y = -1;
            else if (half >= lines - H(tm + 0xA))
                *y = -1;
            else
                *y = (int16_t)((half - a - prb) & ~1u);
        }
    }
    *x = (int16_t)(hct - 1);
}

void func_80098D24(int16_t *x, int16_t *y) {   // __VIGetCurrentPosition
    uint32_t h;
    uint32_t v = beam(&h);
    func_80098B08(h, v, x, y);
}
}
