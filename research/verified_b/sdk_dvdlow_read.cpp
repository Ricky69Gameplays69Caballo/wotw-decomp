// Dolphin SDK dvdlow.c read path (0x80096578..0x80096B24): AlarmHandler (continues the work-around command list),
// AlarmHandlerForTimeout (masks the DI interrupt and reports a timeout, 0x10, to the callback), Read (DI command
// 0xA8: read, with a 10 s / 20 s timeout alarm depending on size), SeekTwiceBeforeRead (queues seek + read),
// DVDLowRead (the drive work-around: type 0 reads directly; type 1 checks whether the new read lands in or right
// after the drive's read-ahead window of the previous read -- if so and the previous read finished less than 5 ms
// ago it delays the read with an alarm, if it is far away it seeks twice first) and DVDLowSeek (command 0xAB).
#include <stdint.h>

#define DI(off) (*(volatile uint32_t *)(0xCC006000u + (off)))
#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define CMD(i, f) (*(volatile uint32_t *)(0x801EF508u + (i) * 0x14 + (f)))
#define WA(off) (*(volatile uint32_t *)(0x801EF508u + (off)))
#define BUSCLK (*(volatile uint32_t *)0x800000F8u)
#define TIMEOUT_ALARM 0x801EF570u
#define DELAY_ALARM 0x801EF548u

extern "C" {
int64_t func_8008E868(void);                                     // __OSGetSystemTime
void func_8008B428(uint32_t mask);                               // __OSMaskInterrupts
void func_8008A560(void *ctx);                                   // OSClearContext
void func_8008A398(void *ctx);                                   // OSSetCurrentContext
void func_80089018(uint32_t alarm);                              // OSCreateAlarm
void func_80089278(uint32_t alarm, uint64_t ticks, uint32_t h);  // OSSetAlarm
uint8_t *func_8009590C(void);                                    // DVDGetCurrentDiskID

int func_80096A94(uint32_t offset, uint32_t cb);
void func_8009666C(uint32_t addr, uint32_t len, uint32_t offset, uint32_t cb);

void func_80096578(uint32_t alarm, void *ctx) {   // AlarmHandler
    uint32_t n = SDA(0x782C);
    uint32_t cmd = CMD(n, 0);
    if (cmd == 1) {
        SDA(0x782C) = SDA(0x782C) + 1;
        func_8009666C(CMD(n, 4), CMD(n, 8), CMD(n, 0xC), CMD(n, 0x10));
    } else if (cmd == 2) {
        SDA(0x782C) = SDA(0x782C) + 1;
        func_80096A94(CMD(n, 0xC), CMD(n, 0x10));
    }
}

void func_800965FC(uint32_t alarm, void *ctx) {   // AlarmHandlerForTimeout
    uint8_t tmp[0x2C8];
    func_8008B428(0x400);
    func_8008A560(tmp);
    func_8008A398(tmp);
    void (*cb)(uint32_t) = (void (*)(uint32_t))SDA(0x7868);
    SDA(0x7868) = 0;
    if (cb)
        cb(0x10);
    func_8008A560(tmp);
    func_8008A398(ctx);
}

void func_8009666C(uint32_t addr, uint32_t len, uint32_t offset, uint32_t cb) {   // Read
    SDA(0x7870) = 0;
    SDA(0x7868) = cb;
    SDA(0x7830) = 1;
    int64_t t = func_8008E868();
    SDA(0x7834) = (uint32_t)t;
    SDA(0x7838) = (uint32_t)((uint64_t)t >> 32);
    DI(0x08) = 0xA8000000u;
    DI(0x0C) = offset >> 2;
    DI(0x10) = len;
    DI(0x14) = addr;
    DI(0x18) = len;
    SDA(0x786C) = len;
    DI(0x1C) = 3;
    uint32_t ticks = len > 0xA00000 ? (BUSCLK >> 2) * 20 : (BUSCLK >> 2) * 10;
    func_80089018(TIMEOUT_ALARM);
    func_80089278(TIMEOUT_ALARM, ticks, 0x800965FCu);
}

void func_8009677C(uint32_t addr, uint32_t len, uint32_t offset, uint32_t cb) {   // SeekTwiceBeforeRead
    uint32_t seek = (offset & 0xFFFF8000u) == 0 ? 0 : (offset & 0xFFFF8000u) + SDA(0x7848);
    CMD(0, 0) = 2;
    CMD(0, 0xC) = seek;
    CMD(0, 0x10) = cb;
    CMD(1, 0) = 1;
    CMD(1, 4) = addr;
    CMD(1, 8) = len;
    CMD(1, 0xC) = offset;
    CMD(1, 0x10) = cb;
    CMD(2, 0) = 0xFFFFFFFFu;
    SDA(0x782C) = 0;
    func_80096A94(seek, cb);
}

static inline void read_now(uint32_t addr, uint32_t len, uint32_t offset, uint32_t cb) {
    CMD(0, 0) = 0xFFFFFFFFu;
    SDA(0x782C) = 0;
    func_8009666C(addr, len, offset, cb);
}

int func_800967FC(uint32_t addr, uint32_t len, uint32_t offset, uint32_t cb) {   // DVDLowRead
    DI(0x18) = len;
    WA(0xC4) = addr;
    WA(0xC8) = len;
    WA(0xCC) = offset;
    uint32_t wa = SDA(0x784C);
    if (wa == 0) {
        read_now(addr, len, offset, cb);
    } else if (wa == 1) {
        if (SDA(0x7DC8) != 0) {
            func_8009677C(addr, len, offset, cb);
        } else {
            uint32_t cur = WA(0xCC) >> 15;
            uint32_t prev_end = (WA(0xBC) - 1 + WA(0xC0)) >> 15;
            uint32_t buf = func_8009590C()[8] != 0 ? 5 : 15;
            if (!(cur > prev_end - 2 || cur < prev_end + buf + 3)) {
                read_now(addr, len, offset, cb);
            } else {
                uint32_t pe = (WA(0xBC) - 1 + WA(0xC0)) >> 15;
                uint32_t c2 = WA(0xCC) >> 15;
                if (pe == c2 || pe + 1 == c2) {
                    int64_t now = func_8008E868();
                    uint32_t bus = BUSCLK >> 2;
                    int64_t last = (int64_t)(((uint64_t)SDA(0x7840) << 32) | SDA(0x783C));
                    int64_t lim = (int64_t)((uint32_t)(((uint64_t)0x10624DD3u * bus) >> 32) >> 6) * 5;
                    int64_t diff = now - last;
                    if (lim < diff) {
                        read_now(addr, len, offset, cb);
                    } else {
                        CMD(0, 0) = 1;
                        CMD(0, 4) = addr;
                        CMD(0, 8) = len;
                        CMD(0, 0xC) = offset;
                        CMD(0, 0x10) = cb;
                        CMD(1, 0) = 0xFFFFFFFFu;
                        SDA(0x782C) = 0;
                        uint32_t extra = ((uint32_t)(((uint64_t)0x431BDE83u * bus) >> 32) >> 15) * 500 >> 3;
                        func_80089018(DELAY_ALARM);
                        func_80089278(DELAY_ALARM, (uint64_t)(lim - diff) + extra, 0x80096578u);
                    }
                } else {
                    func_8009677C(addr, len, offset, cb);
                }
            }
        }
    }
    return 1;
}

int func_80096A94(uint32_t offset, uint32_t cb) {   // DVDLowSeek
    SDA(0x7868) = cb;
    SDA(0x7870) = 0;
    DI(0x08) = 0xAB000000u;
    DI(0x0C) = offset >> 2;
    DI(0x1C) = 1;
    uint32_t ticks = (BUSCLK >> 2) * 10;
    func_80089018(TIMEOUT_ALARM);
    func_80089278(TIMEOUT_ALARM, ticks, 0x800965FCu);
    return 1;
}
}
