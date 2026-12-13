// Dolphin SDK GXPerf.c (GXSetGPMetric 0x800AA92C, GXReadGPMetric 0x800AB174), GXDisplayList.c GXCallDisplayList
// (0x800D14E4) and the empty __GXUpdateBPMask (0x800A8330). GXSetGPMetric first turns off whatever counters the previous
// perf0 / perf1 metrics enabled (XF 0x1006, BP 0x23 / 0x24 / 0x67, the CP perf-select field in __GXData+0x5A4 or the
// CP clock register +6), then programs the new ones and clears bpSentNot. __GXData: perf0 +0x59C, perf1 +0x5A0,
// cpPerfSel word +0x5A4.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define GX SDA(0x68F8)
#define CPREG SDA(0x7684)
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define WGPIPE_B (*(volatile uint8_t *)0xCC008000u)
#define WGPIPE_W (*(volatile uint32_t *)0xCC008000u)

extern "C" {
void func_800A5CF4(void);   // __GXSetDirtyState
void func_800A5E44(void);   // __GXSendFlushPrim

static inline void xf(uint32_t v) {
    WGPIPE_B = 0x10;
    WGPIPE_W = 0x1006;
    WGPIPE_W = v;
}

static inline void ras(uint32_t v) {
    WGPIPE_B = 0x61;
    WGPIPE_W = v;
}

static inline void cpSel(uint32_t gx, uint32_t n) {
    W(gx + 0x5A4) = (W(gx + 0x5A4) & ~0xF0u) | (n << 4);
    WGPIPE_B = 8;
    WGPIPE_B = 0x20;
    WGPIPE_W = W(gx + 0x5A4);
}

void func_800AA92C(uint32_t perf0, uint32_t perf1) {   // GXSetGPMetric
    uint32_t gx = GX;
    int32_t old0 = (int32_t)W(gx + 0x59C);
    if (old0 == 0x22 || (old0 >= 0 && old0 < 0xB))
        xf(0);
    else if (old0 >= 0xB && old0 < 0x1B)
        ras(0x23000000u);
    else if (old0 >= 0x1B && old0 < 0x22)
        ras(0x24000000u);
    gx = GX;
    int32_t old1 = (int32_t)W(gx + 0x5A0);
    if (old1 == 0x15 || (old1 >= 0 && old1 < 9))
        ras(0x67000000u);
    else if (old1 >= 9 && old1 < 0x11)
        cpSel(gx, 0);
    else if (old1 >= 0x11 && old1 < 0x15)
        H(CPREG + 6) = 0;
    gx = GX;
    W(gx + 0x59C) = perf0;
    switch (W(gx + 0x59C)) {
    case 0: xf(0x273); break;
    case 1: xf(0x14A); break;
    case 2: xf(0x16B); break;
    case 3: xf(0x84); break;
    case 4: xf(0xC6); break;
    case 5: xf(0x210); break;
    case 6: xf(0x252); break;
    case 7: xf(0x231); break;
    case 8: xf(0x1AD); break;
    case 9: xf(0x1CE); break;
    case 10: xf(0x153); break;
    case 34: xf(0x21); break;
    case 11: ras(0x23010000u - 0x5181); break;
    case 12: ras(0x23010000u - 0x7181); break;
    case 13: ras(0x23010000u - 0x6181); break;
    case 14: ras(0x23000000u + 0x1E7F); break;
    case 15: ras(0x23010000u - 0x53C1); break;
    case 16: ras(0x23010000u - 0x5381); break;
    case 17: ras(0x23010000u - 0x5341); break;
    case 18: ras(0x23010000u - 0x5301); break;
    case 19: ras(0x23010000u - 0x52C1); break;
    case 20: ras(0x23010000u - 0x5281); break;
    case 21: ras(0x23010000u - 0x5241); break;
    case 22: ras(0x23010000u - 0x5201); break;
    case 23: ras(0x23010000u - 0x51C1); break;
    case 24: ras(0x23010000u - 0x5D81); break;
    case 25: ras(0x23010000u - 0x5981); break;
    case 26: ras(0x23010000u - 0x5581); break;
    case 27: ras(0x24030000u - 0x3F3A); break;
    case 28: ras(0x24030000u - 0x3E95); break;
    case 29: ras(0x24030000u - 0x3F19); break;
    case 30: ras(0x24030000u - 0x3EF8); break;
    case 31: ras(0x24030000u - 0x3ED7); break;
    case 32: ras(0x24030000u - 0x3EB6); break;
    case 33: ras(0x24030000u - 0x3E53); break;
    default: break;
    }
    gx = GX;
    W(gx + 0x5A0) = perf1;
    switch (W(gx + 0x5A0)) {
    case 0: ras(0x67000042u); break;
    case 1: ras(0x67000084u); break;
    case 2: ras(0x67000063u); break;
    case 3: ras(0x67000129u); break;
    case 8: ras(0x67000252u); break;
    case 21: ras(0x67000021u); break;
    case 4: ras(0x6700014Bu); break;
    case 5: ras(0x6700018Du); break;
    case 6: ras(0x670001CFu); break;
    case 7: ras(0x67000211u); break;
    case 9: cpSel(gx, 2); break;
    case 10: cpSel(gx, 3); break;
    case 11: cpSel(gx, 4); break;
    case 12: cpSel(gx, 5); break;
    case 13: cpSel(gx, 6); break;
    case 14: cpSel(gx, 7); break;
    case 15: cpSel(gx, 9); break;
    case 16: cpSel(gx, 8); break;
    case 17: H(CPREG + 6) = 2; break;
    case 18: H(CPREG + 6) = 3; break;
    case 19: H(CPREG + 6) = 4; break;
    case 20: H(CPREG + 6) = 5; break;
    default: break;
    }
    H(GX + 2) = 0;
}

static inline uint32_t readCounter(uint32_t lo_off) {
    uint32_t cp = CPREG;
    uint32_t old = H(cp + lo_off + 2), lo, hi;
    for (;;) {
        lo = H(cp + lo_off);
        hi = H(cp + lo_off + 2);
        if (hi == old)
            break;
        old = hi;
    }
    return (hi << 16) | lo;
}

void func_800AB174(uint32_t cnt0, uint32_t cnt1) {   // GXReadGPMetric
    uint32_t c0 = readCounter(0x40);
    uint32_t c1 = readCounter(0x44);
    uint32_t c2 = readCounter(0x48);
    uint32_t c3 = readCounter(0x4C);
    int32_t p0 = (int32_t)W(GX + 0x59C);
    if (p0 == 10)
        W(cnt0) = c1 * 1000 / c0;
    else if (p0 >= 0 && p0 < 0x23)
        W(cnt0) = c0;
    else
        W(cnt0) = 0;
    switch (W(GX + 0x5A0)) {
    case 0: W(cnt1) = c3 << 2; break;
    case 1: case 2: case 3: case 8: case 9: case 10: case 11: case 12: case 13: case 14: case 15: case 16: case 21:
        W(cnt1) = c3;
        break;
    case 4: W(cnt1) = c2 + (c3 << 1); break;
    case 5: W(cnt1) = c2 * 3 + (c3 << 2); break;
    case 6: W(cnt1) = c2 * 5 + c3 * 6; break;
    case 7: W(cnt1) = c2 * 7 + (c3 << 3); break;
    case 17: case 18: case 19: case 20: W(cnt1) = c2; break;
    default: W(cnt1) = 0; break;
    }
}

void func_800D14E4(uint32_t list, uint32_t nbytes) {   // GXCallDisplayList
    if (W(GX + 0x5AC))
        func_800A5CF4();
    if (W(GX) == 0)
        func_800A5E44();
    WGPIPE_B = 0x40;
    WGPIPE_W = list;
    WGPIPE_W = nbytes;
}

void func_800A8330(void) {   // __GXUpdateBPMask
}
}
