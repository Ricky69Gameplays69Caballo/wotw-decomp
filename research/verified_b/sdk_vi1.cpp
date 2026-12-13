// Dolphin SDK vi.c (0x800970D4..0x800975E4): __VIRetraceHandler (acknowledges the four display interrupts; DI2 /
// DI3 report the beam position to the position callback, DI0 / DI1 count a retrace, run the pre-retrace callback,
// flush the shadow registers whose bits are set in the 64-bit changed mask -- highest register first -- once the
// field parity allows, then the post-retrace callback and wake the retrace waiters), getTiming (TV mode -> timing
// record in the table at 0x80186A70) and __VIInit (programs every timing register from the record).
#include <stdint.h>

#define VIH(off) (*(volatile uint16_t *)(0xCC002000u + (off)))
#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define retraceCount SDA(0x7824)
#define Changed SDA(0x7820)
#define PreCB SDA(0x7814)
#define PostCB SDA(0x7810)
#define PositionCallback SDA(0x780C)
#define changeMode SDA(0x77F0)
#define SHADOW 0x801EF5D8u
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))

extern "C" {
void func_8008A560(void *ctx);   // OSClearContext
void func_8008A398(void *ctx);   // OSSetCurrentContext
void func_80098D24(int16_t *x, int16_t *y);   // __VIGetCurrentPosition
uint32_t func_800989A0(void);    // getCurrentFieldEvenOdd
void func_800927EC(void);        // SIRefreshSamplingRate
void func_8008DEAC(uint32_t queue);   // OSWakeupThread

void func_800970D4(int intr, void *ctx) {   // __VIRetraceHandler
    uint8_t tmp[0x2C8];
    uint32_t reason = 0;
    static const uint16_t regs[4] = {0x30, 0x34, 0x38, 0x3C};
    for (int i = 0; i < 4; i++) {
        uint16_t v = VIH(regs[i]);
        if (v & 0x8000) {
            VIH(regs[i]) = v & 0x7FFF;
            reason |= 1u << i;
        }
    }
    if ((reason & 4) || (reason & 8)) {
        func_8008A560(tmp);
        func_8008A398(tmp);
        if (PositionCallback != 0) {
            int16_t x, y;
            func_80098D24(&x, &y);
            ((void (*)(int, int))PositionCallback)(x, y);
        }
        func_8008A560(tmp);
        func_8008A398(ctx);
        return;
    }
    retraceCount = retraceCount + 1;
    func_8008A560(tmp);
    func_8008A398(tmp);
    if (PreCB != 0)
        ((void (*)(uint32_t))PreCB)(retraceCount);
    if (Changed != 0) {
        int ok;
        if (changeMode == 1 && func_800989A0() == 0) {
            ok = 0;
        } else {
            for (;;) {
                uint64_t mask = ((uint64_t)SDA(0x77E8) << 32) | SDA(0x77E4);
                if (mask == 0)
                    break;
                int n = __builtin_clzll(mask);
                VIH(n * 2) = H(SHADOW + 0x78 + n * 2);
                uint64_t bit = 1ull << (63 - n);
                uint64_t left = (((uint64_t)SDA(0x77E8) << 32) | SDA(0x77E4)) & ~bit;
                SDA(0x77E4) = (uint32_t)left;
                SDA(0x77E8) = (uint32_t)(left >> 32);
            }
            changeMode = 0;
            SDA(0x77E0) = *(volatile uint32_t *)(SHADOW + 0x144);
            SDA(0x77DC) = *(volatile uint32_t *)(SHADOW + 0x118);
            SDA(0x77D4) = SDA(0x77D8);
            ok = 1;
        }
        if (ok) {
            Changed = 0;
            func_800927EC();
        }
    }
    if (PostCB != 0) {
        func_8008A560(tmp);
        ((void (*)(uint32_t))PostCB)(retraceCount);
    }
    func_8008DEAC(0x80259B84u);
    func_8008A560(tmp);
    func_8008A398(ctx);
}

uint32_t func_80097348(uint32_t mode) {   // getTiming
    const uint32_t base = 0x80186A70u;
    switch (mode) {
    case 0:
    case 20:
        return base + 0x44;
    case 1:
    case 21:
        return base + 0x6A;
    case 2:
        return base + 0x128;
    case 3:
        return base + 0x14E;
    case 4:
    case 16:
        return base + 0x90;
    case 5:
    case 17:
        return base + 0xB6;
    case 8:
        return base + 0xDC;
    case 9:
        return base + 0x102;
    case 24:
        return base + 0x174;
    case 26:
        return base + 0x19A;
    default:
        return 0;
    }
}

void func_800973E8(uint32_t mode) {   // __VIInit
    uint32_t nonInter = mode >> 2;
    *(volatile uint32_t *)0x800000CCu = nonInter;
    uint32_t inter = mode & 2;
    uint32_t tm = func_80097348(mode);
    VIH(2) = 2;
    volatile uint32_t i;
    for (i = 0; i < 1000; i += 8)
        ;
    VIH(2) = 0;
    VIH(6) = H(tm + 0x1A);
    VIH(4) = (uint16_t)(B(tm + 0x1E) | (B(tm + 0x1D) << 8));
    VIH(0xA) = (uint16_t)(B(tm + 0x1C) | (B(tm + 0x1F) << 7));
    VIH(8) = (uint16_t)(H(tm + 0x20) << 1);
    VIH(0) = B(tm);
    VIH(0xE) = (uint16_t)(H(tm + 4) + (H(tm + 2) * 2 - 2));
    VIH(0xC) = (uint16_t)(H(tm + 8) + 2);
    VIH(0x12) = (uint16_t)(H(tm + 6) + (H(tm + 2) * 2 - 2));
    VIH(0x10) = (uint16_t)(H(tm + 0xA) + 2);
    VIH(0x16) = (uint16_t)(B(tm + 0xC) | (H(tm + 0x10) << 5));
    VIH(0x14) = (uint16_t)(B(tm + 0xE) | (H(tm + 0x14) << 5));
    VIH(0x1A) = (uint16_t)(B(tm + 0xD) | (H(tm + 0x12) << 5));
    VIH(0x18) = (uint16_t)(B(tm + 0xF) | (H(tm + 0x16) << 5));
    VIH(0x48) = 0x2828;
    VIH(0x36) = 1;
    VIH(0x34) = 0x1001;
    uint32_t hlw = H(tm + 0x18);
    VIH(0x32) = (uint16_t)(H(tm + 0x1A) + 1);
    VIH(0x30) = (uint16_t)(((hlw >> 1) + 1) | 0x1000);
    if (mode == 2 || mode == 3 || mode == 0x1A) {
        VIH(2) = (uint16_t)((nonInter << 8) | 5);
        VIH(0x6C) = 1;
    } else {
        VIH(2) = (uint16_t)((inter << 2) | 1 | (nonInter << 8));
        VIH(0x6C) = 0;
    }
}
}
