// Dolphin SDK ai.c (0x8009AA4C..0x8009AE80): DMA callback registration, audio DMA setup / start / stop through the
// DSP interface halfwords 0xCC005030 / 32 / 36, and the streaming controls on the AI registers (0xCC006C00 control:
// bit 0 play, bit 1 stream rate, 0x20 reset sample count, 0x40 DSP rate; 0xCC006C04 volume left / right bytes;
// 0xCC006C0C sample trigger). Changing the play state or a sample rate mutes the stream, re-runs the sample-rate
// converter start-up (__AI_SRC_INIT, 0x8009B170) with interrupts off, then restores the volumes -- in swapped order
// for the play-state path, exactly as the shipped SDK does.
#include <stdint.h>

#define AICR (*(volatile uint32_t *)0xCC006C00u)
#define AIVR (*(volatile uint32_t *)0xCC006C04u)
#define AIIT (*(volatile uint32_t *)0xCC006C0Cu)
#define DSPH(off) (*(volatile uint16_t *)(0xCC005000u + (off)))
#define __AIDMACallback (*(volatile uint32_t *)0x80259C0Cu)

extern "C" {
int func_8008B060(void);        // OSDisableInterrupts
int func_8008B088(int level);   // OSRestoreInterrupts
void func_8009B170(void);       // __AI_SRC_INIT

uint32_t func_8009AA4C(uint32_t cb) {   // AIRegisterDMACallback
    uint32_t old = __AIDMACallback;
    int level = func_8008B060();
    __AIDMACallback = cb;
    func_8008B088(level);
    return old;
}

void func_8009AA90(uint32_t addr, uint32_t len) {   // AIInitDMA
    int level = func_8008B060();
    DSPH(0x30) = (uint16_t)((DSPH(0x30) & 0xFC00) | (addr >> 16));
    DSPH(0x32) = (uint16_t)((DSPH(0x32) & 0x001F) | (addr & 0xFFFF));
    DSPH(0x36) = (uint16_t)((DSPH(0x36) & 0x8000) | ((len >> 5) & 0xFFFF));
    func_8008B088(level);
}

void func_8009AB18(void) { DSPH(0x36) = DSPH(0x36) | 0x8000; }   // AIStartDMA
void func_8009AB30(void) { DSPH(0x36) = DSPH(0x36) & ~0x8000; }  // AIStopDMA
void func_8009AB48(void) { AICR = (AICR & ~0x20u) | 0x20; }       // AIResetStreamSampleCount
void func_8009AB60(uint32_t trigger) { AIIT = trigger; }          // AISetStreamTrigger

uint32_t func_8009AC44(void) { return AICR & 1; }                 // AIGetStreamPlayState
uint32_t func_8009AD34(void) { return ((AICR >> 6) & 1) ^ 1; }    // AIGetDSPSampleRate
uint32_t func_8009AE1C(void) { return (AICR >> 1) & 1; }          // AIGetStreamSampleRate
void func_8009AE2C(uint32_t v) { AIVR = (AIVR & ~0xFFu) | (v & 0xFF); }              // AISetStreamVolLeft
uint32_t func_8009AE48(void) { return AIVR & 0xFF; }                                  // AIGetStreamVolLeft
void func_8009AE58(uint32_t v) { AIVR = (AIVR & ~0xFF00u) | ((v & 0xFF) << 8); }     // AISetStreamVolRight
uint32_t func_8009AE74(void) { return (AIVR >> 8) & 0xFF; }                           // AIGetStreamVolRight

void func_8009AB6C(uint32_t state) {   // AISetStreamPlayState
    if (state == func_8009AC44())
        return;
    if (func_8009AE1C() == 0 && state == 1) {
        uint32_t right = func_8009AE74();
        uint32_t left = func_8009AE48();
        func_8009AE58(0);
        func_8009AE2C(0);
        int level = func_8008B060();
        func_8009B170();
        AICR = (AICR & ~0x20u) | 0x20;
        AICR = (AICR & ~1u) | 1;
        func_8008B088(level);
        func_8009AE2C(right);
        func_8009AE58(left);
    } else {
        AICR = (AICR & ~1u) | state;
    }
}

void func_8009AC54(uint32_t rate) {   // AISetDSPSampleRate
    if (rate == func_8009AD34())
        return;
    AICR = AICR & ~0x40u;
    if (rate != 0)
        return;
    uint32_t left = func_8009AE48();
    uint32_t right = func_8009AE74();
    uint32_t play = AICR & 1;
    uint32_t srate = func_8009AE1C();
    func_8009AE2C(0);
    func_8009AE58(0);
    int level = func_8008B060();
    func_8009B170();
    AICR = (AICR & ~0x20u) | 0x20;
    AICR = (AICR & ~2u) | (srate << 1);
    AICR = (AICR & ~1u) | play;
    AICR = AICR | 0x40;
    func_8008B088(level);
    func_8009AE2C(left);
    func_8009AE58(right);
}

void func_8009AD48(uint32_t rate) {   // __AI_set_stream_sample_rate
    if (rate == func_8009AE1C())
        return;
    uint32_t play = AICR & 1;
    uint32_t left = func_8009AE48();
    uint32_t right = func_8009AE74();
    func_8009AE58(0);
    func_8009AE2C(0);
    uint32_t dsp = AICR & 0x40;
    AICR = AICR & ~0x40u;
    int level = func_8008B060();
    func_8009B170();
    AICR = AICR | dsp;
    AICR = (AICR & ~0x20u) | 0x20;
    AICR = (AICR & ~2u) | (rate << 1);
    func_8008B088(level);
    func_8009AB6C(play);
    func_8009AE2C(left);
    func_8009AE58(right);
}
}
