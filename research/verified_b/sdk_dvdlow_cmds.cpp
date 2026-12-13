// Dolphin SDK dvdlow.c command issuers (0x80096B28..0x800970D0): wait for cover close, read disk ID (0xA8000040),
// stop motor (0xE3), request error (0xE0), inquiry (0x12), audio stream (0xE1 | sub-command), request audio status
// (0xE2 | sub), audio buffer config (0xE4, bit 16 = enable), the drive reset pulse through the PI reset register
// 0xCC003024 (held for 12 us), break, clear callback, the work-around type setter and the alarm test. Each command
// sets the low-level callback, fills the DI command buffer, starts the transfer (DICR 1 = immediate, 3 = DMA) and
// arms the 10 s timeout alarm.
#include <stdint.h>

#define DI(off) (*(volatile uint32_t *)(0xCC006000u + (off)))
#define PI_RESET (*(volatile uint32_t *)0xCC003024u)
#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define Callback SDA(0x7868)
#define BUSCLK (*(volatile uint32_t *)0x800000F8u)
#define TIMEOUT_ALARM 0x801EF570u

extern "C" {
void func_80089018(uint32_t alarm);                              // OSCreateAlarm
void func_80089278(uint32_t alarm, uint64_t ticks, uint32_t h);  // OSSetAlarm
int64_t func_8008E868(void);                                     // __OSGetSystemTime
int func_8008B060(void);
int func_8008B088(int level);

static inline void arm_timeout(void) {
    uint32_t ticks = (BUSCLK >> 2) * 10;
    func_80089018(TIMEOUT_ALARM);
    func_80089278(TIMEOUT_ALARM, ticks, 0x800965FCu);
}

int func_80096B28(uint32_t cb) {   // DVDLowWaitCoverClose
    Callback = cb;
    SDA(0x7854) = 1;
    SDA(0x7870) = 0;
    DI(0x04) = 2;
    return 1;
}

int func_80096B54(uint32_t addr, uint32_t cb) {   // DVDLowReadDiskID
    Callback = cb;
    SDA(0x7870) = 0;
    DI(0x08) = 0xA8000040u;
    DI(0x0C) = 0;
    DI(0x10) = 0x20;
    DI(0x14) = addr;
    DI(0x18) = 0x20;
    DI(0x1C) = 3;
    arm_timeout();
    return 1;
}

static inline int immediate(uint32_t cmd, uint32_t cb) {
    Callback = cb;
    SDA(0x7870) = 0;
    DI(0x08) = cmd;
    DI(0x1C) = 1;
    arm_timeout();
    return 1;
}

int func_80096BF8(uint32_t cb) { return immediate(0xE3000000u, cb); }   // DVDLowStopMotor
int func_80096C84(uint32_t cb) { return immediate(0xE0000000u, cb); }   // DVDLowRequestError

int func_80096D10(uint32_t addr, uint32_t cb) {   // DVDLowInquiry
    Callback = cb;
    SDA(0x7870) = 0;
    DI(0x08) = 0x12000000u;
    DI(0x10) = 0x20;
    DI(0x14) = addr;
    DI(0x18) = 0x20;
    DI(0x1C) = 3;
    arm_timeout();
    return 1;
}

int func_80096DAC(uint32_t sub, uint32_t len, uint32_t offset, uint32_t cb) {   // DVDLowAudioStream
    Callback = cb;
    SDA(0x7870) = 0;
    DI(0x08) = sub | 0xE1000000u;
    DI(0x0C) = offset >> 2;
    DI(0x10) = len;
    DI(0x1C) = 1;
    arm_timeout();
    return 1;
}

int func_80096E44(uint32_t sub, uint32_t cb) { return immediate(sub | 0xE2000000u, cb); }   // DVDLowRequestAudioStatus

int func_80096ED0(int enable, uint32_t size, uint32_t cb) {   // DVDLowAudioBufferConfig
    Callback = cb;
    SDA(0x7870) = 0;
    DI(0x08) = size | ((enable ? 0x10000u : 0) | 0xE4000000u);
    DI(0x1C) = 1;
    arm_timeout();
    return 1;
}

void func_80096F6C(void) {   // DVDLowReset
    DI(0x04) = 2;
    uint32_t reg = PI_RESET;
    PI_RESET = (reg & ~4u) | 1;
    int64_t t0 = func_8008E868();
    int64_t wait = (int64_t)((((uint32_t)(((uint64_t)0x431BDE83u * (BUSCLK >> 2)) >> 32) >> 15) * 12) >> 3);
    while (func_8008E868() - t0 < wait)
        ;
    PI_RESET = reg | 5;
    SDA(0x7858) = 1;
    int64_t t = func_8008E868();
    SDA(0x785C) = (uint32_t)t;
    SDA(0x7860) = (uint32_t)((uint64_t)t >> 32);
}

int func_80097028(void) {   // DVDLowBreak
    SDA(0x7870) = 1;
    SDA(0x7850) = 1;
    return 1;
}

uint32_t func_8009703C(void) {   // DVDLowClearCallback
    DI(0x04) = 0;
    uint32_t old = Callback;
    SDA(0x7854) = 0;
    Callback = 0;
    return old;
}

void func_80097058(uint32_t type, uint32_t seek) {   // __DVDLowSetWAType
    int level = func_8008B060();
    SDA(0x784C) = type;
    SDA(0x7848) = seek;
    func_8008B088(level);
}

int func_8009709C(uint32_t alarm) {   // __DVDLowTestAlarm
    if (alarm == 0x801EF598u)
        return 1;
    if (alarm == 0x801EF570u)
        return 1;
    return 0;
}
}
