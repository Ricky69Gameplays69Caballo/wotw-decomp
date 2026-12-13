// Dolphin OS OSAudioSystem.c: __OSInitAudioSystem (0x80089A4C), __OSStopAudioSystem (0x80089C08).
#include <stdint.h>
extern "C" {

#define __DSPRegs ((volatile uint16_t *)0xCC005000u)
#define ArenaHi (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x79A8u))


void *func_800827D0(void *dst, const void *src, uint32_t n);          // memcpy
void func_80089D20(void *addr, uint32_t len);                         // DCFlushRange
uint32_t func_8008E860(void);                                         // OSGetTick

static void *OSGetArenaHi(void) { return reinterpret_cast<void *>(ArenaHi); }

void __OSInitAudioSystem(void) {
    uint32_t r28;
    uint16_t r3;
    uint16_t r5;
    uint16_t r4;
    volatile uint32_t *dmaMain = reinterpret_cast<volatile uint32_t *>(0xCC005020u);
    volatile uint32_t *dmaAram = reinterpret_cast<volatile uint32_t *>(0xCC005024u);
    volatile uint32_t *dmaLen = reinterpret_cast<volatile uint32_t *>(0xCC005028u);

    func_800827D0((uint8_t *)OSGetArenaHi() - 128, (void *)0x81000000, 128);       /* save the 128 bytes below the arena end ... */
    func_800827D0((void *)0x81000000, (void *)0x80184B30, 128);                    /* ... put the DSP boot code in their place */
    func_80089D20((void *)0x81000000, 128);
    __DSPRegs[9] = 0x43;
    __DSPRegs[5] = 0x8ac;
    __DSPRegs[5] |= 1;
    while (__DSPRegs[5] & 1) {}
    do {
        __DSPRegs[0] = 0;
    } while ((((uint32_t)__DSPRegs[2] << 16) | __DSPRegs[3]) & 0x80000000u);
    *dmaMain = 0x01000000;
    *dmaAram = 0;
    *dmaLen = 0x20;
    r3 = __DSPRegs[5];
    while (!(r3 & 0x20)) r3 = __DSPRegs[5];
    __DSPRegs[5] = r3;
    r28 = func_8008E860();
    while ((int32_t)(func_8008E860() - r28) < 0x892) {}
    *dmaMain = 0x01000000;
    *dmaAram = 0;
    *dmaLen = 0x20;
    r3 = __DSPRegs[5];
    while (!(r3 & 0x20)) r3 = __DSPRegs[5];
    __DSPRegs[5] = r3;
    __DSPRegs[5] &= ~0x0800;
    while (__DSPRegs[5] & 0x400) {}
    __DSPRegs[5] &= ~0x0004;
    r5 = __DSPRegs[2];
    while (!(r5 & 0x8000)) r5 = __DSPRegs[2];
    uint16_t cr = __DSPRegs[5];                      /* the original schedules the mailbox-low read between the DSPCR read and write */
    r4 = __DSPRegs[3];
    (void)r4;
    __DSPRegs[5] = cr | 4;
    __DSPRegs[5] = 0x8ac;
    __DSPRegs[5] |= 1;
    while (__DSPRegs[5] & 1) {}
    func_800827D0((void *)0x81000000, (uint8_t *)OSGetArenaHi() - 128, 128);       /* restore the saved bytes */
}

void __OSStopAudioSystem(void) {
    uint32_t r30;
    __DSPRegs[5] = 0x804;
    __DSPRegs[27] &= ~0x8000;
    while (__DSPRegs[5] & 0x400) {}
    while (__DSPRegs[5] & 0x200) {}
    __DSPRegs[5] = 0x8ac;
    __DSPRegs[0] = 0;
    while ((((uint32_t)__DSPRegs[2] << 16) | __DSPRegs[3]) & 0x80000000u) {}
    r30 = func_8008E860();
    while ((int32_t)(func_8008E860() - r30) < 0x2c) {}
    __DSPRegs[5] |= 1;
    while (__DSPRegs[5] & 1) {}
}
}

