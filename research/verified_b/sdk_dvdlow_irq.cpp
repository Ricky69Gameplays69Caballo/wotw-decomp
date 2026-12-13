// Dolphin SDK dvdlow.c: __DVDInitWA (0x80096258) and __DVDInterruptHandler (0x80096298). The handler records the
// end time of a finished read, decodes the DI status register (0xCC006000: transfer-complete 0x10, error 0x04,
// break 0x40 with their mask bits one position lower) and acknowledges it, handles the cover register
// (0xCC006004) during a cover-close reset window or while waiting for the cover, then either continues the queued
// work-around command list at 0x801EF508 (entries {command, address, length, offset, callback}: 1 = read,
// 2 = seek) or clears it, and finally calls the low-level callback with the collected reason bits under a
// temporary OS context.
#include <stdint.h>

#define DISR (*(volatile uint32_t *)0xCC006000u)
#define DICVR (*(volatile uint32_t *)0xCC006004u)
#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define CMD(i, f) (*(volatile uint32_t *)(0x801EF508u + (i) * 0x14 + (f)))
#define WA(off) (*(volatile uint32_t *)(0x801EF508u + (off)))

extern "C" {
void func_80097058(int type, int seek);   // __DVDLowSetWAType
void func_80088FC0(void);                 // OSInitAlarm
int64_t func_8008E868(void);              // __OSGetSystemTime
void func_800892E0(uint32_t alarm);       // OSCancelAlarm
void func_8009666C(uint32_t addr, uint32_t len, uint32_t off, uint32_t cb);   // Read
void func_80096A94(uint32_t off, uint32_t cb);                              // DVDLowSeek
void func_8008A560(void *ctx);            // OSClearContext
void func_8008A398(void *ctx);            // OSSetCurrentContext

void func_80096258(void) {   // __DVDInitWA
    SDA(0x782C) = 0;
    CMD(0, 0) = 0xFFFFFFFFu;
    func_80097058(0, 0);
    func_80088FC0();
}

void func_80096298(int intr, void *ctx) {   // __DVDInterruptHandler
    uint8_t tmp[0x2C8];
    uint32_t reason = 0;
    if (SDA(0x7830) != 0) {
        int64_t t = func_8008E868();
        SDA(0x783C) = (uint32_t)t;
        SDA(0x7840) = (uint32_t)((uint64_t)t >> 32);
        SDA(0x7DC8) = 0;
        WA(0xB8) = WA(0xC4);
        WA(0xBC) = WA(0xC8);
        WA(0xC0) = WA(0xCC);
        if (SDA(0x7870) == 1)
            reason |= 8;
    }
    SDA(0x7830) = 0;
    SDA(0x7870) = 0;
    uint32_t sr = DISR;
    uint32_t mask = sr & 0x2A;
    uint32_t cause = (sr & 0x54) & (mask << 1);
    if (cause & 0x40)
        reason |= 8;
    if (cause & 0x10)
        reason |= 1;
    if (cause & 4)
        reason |= 2;
    if (reason != 0) {
        SDA(0x7858) = 0;
        func_800892E0(0x801EF508u + 0x68);
    }
    DISR = cause | mask;
    int cover_done = 0;
    if (SDA(0x7858) != 0) {
        int64_t now = func_8008E868();
        uint32_t lim = ((uint32_t)(((uint64_t)0x10624DD3u * (*(volatile uint32_t *)0x800000F8u >> 2)) >> 32) >> 6) * 200;
        int64_t last = (int64_t)(((uint64_t)SDA(0x7860) << 32) | SDA(0x785C));
        if (now - last < (int64_t)lim) {
            uint32_t cvr = DICVR;
            if ((cvr & 4) & ((cvr << 1) & 4)) {
                void (*cb)(uint32_t) = (void (*)(uint32_t))SDA(0x7864);
                if (cb)
                    cb(4);
                SDA(0x7864) = 0;
            }
            DICVR = DICVR;
            cover_done = 1;
        }
    }
    if (!cover_done) {
        if (SDA(0x7854) != 0) {
            uint32_t cvr = DICVR;
            uint32_t m = cvr & 2;
            uint32_t c = (cvr & 4) & ((cvr << 1) & 4);
            if (c & 4)
                reason |= 4;
            DICVR = c | m;
            SDA(0x7854) = 0;
        } else {
            DICVR = 0;
        }
    }
    if ((reason & 8) && SDA(0x7850) == 0)
        reason &= ~8u;
    if (reason & 1) {
        uint32_t n = SDA(0x782C);
        uint32_t cmd = CMD(n, 0);
        if (cmd == 1) {
            SDA(0x782C) = SDA(0x782C) + 1;
            func_8009666C(CMD(n, 4), CMD(n, 8), CMD(n, 0xC), CMD(n, 0x10));
            return;
        }
        if (cmd == 2) {
            SDA(0x782C) = SDA(0x782C) + 1;
            func_80096A94(CMD(n, 0xC), CMD(n, 0x10));
            return;
        }
    } else {
        CMD(0, 0) = 0xFFFFFFFFu;
        SDA(0x782C) = 0;
    }
    func_8008A560(tmp);
    func_8008A398(tmp);
    if (reason != 0) {
        void (*cb)(uint32_t) = (void (*)(uint32_t))SDA(0x7868);
        SDA(0x7868) = 0;
        if (cb)
            cb(reason);
        SDA(0x7850) = 0;
    }
    func_8008A560(tmp);
    func_8008A398(ctx);
}
}
