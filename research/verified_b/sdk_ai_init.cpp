// Dolphin SDK ai.c: AIInit (0x8009AE84: tick-based timing constants for the sample-rate converter start-up, stream
// reset, muted volumes, 48 kHz stream / 32 kHz DSP rates, the two interrupt handlers) and the interrupt handlers
// __AIDHandler (0x8009AFF0: stream sample-count interrupt -> AIS callback with the sample counter) and __AIDSPHandler
// (0x8009B06C: audio DMA interrupt -> DMA callback, optionally on the caller-supplied stack via
// __AICallbackStackSwitch, guarded against re-entry). Both handlers run the callback under a cleared temporary OS
// context, as the SDK does.
#include <stdint.h>

#define AICR (*(volatile uint32_t *)0xCC006C00u)
#define AIVR (*(volatile uint32_t *)0xCC006C04u)
#define AISCNT (*(volatile uint32_t *)0xCC006C08u)
#define AIIT (*(volatile uint32_t *)0xCC006C0Cu)
#define DSP_CSR (*(volatile uint16_t *)0xCC00500Au)
#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define __AIS_Callback SDA(0x7798)
#define __AID_Callback SDA(0x7794)
#define __CallbackStack SDA(0x7790)
#define __AID_Active SDA(0x7784)
#define __AI_init_flag SDA(0x7788)

extern "C" {
void func_80088F94(uint32_t version);                   // OSRegisterVersion
void func_8009AD48(uint32_t rate);                      // __AI_set_stream_sample_rate
void func_8009AC54(uint32_t rate);                      // AISetDSPSampleRate
void func_8008B0AC(int intr, uint32_t handler);         // __OSSetInterruptHandler
void func_8008B4B0(uint32_t mask);                      // __OSUnmaskInterrupts
void func_8008A560(void *ctx);                          // OSClearContext
void func_8008A398(void *ctx);                          // OSSetCurrentContext
void func_8009B118(uint32_t cb);                        // __AICallbackStackSwitch

static inline uint32_t ns_ticks(uint32_t t, uint32_t ns) {
    return (uint32_t)(((uint64_t)0x10624DD3u * (t * ns)) >> 32) >> 9;
}

void func_8009AE84(uint32_t stack) {
    if (__AI_init_flag == 1)
        return;
    func_80088F94(SDA(0x7D90));
    uint32_t t = (uint32_t)(((uint64_t)0x431BDE83u * (*(volatile uint32_t *)0x800000F8u >> 2)) >> 32) >> 15;
    SDA(0x777C) = ns_ticks(t, 0x7B24);
    SDA(0x7774) = ns_ticks(t, 0xA428);
    SDA(0x776C) = ns_ticks(t, 0xA410);
    SDA(0x775C) = ns_ticks(t, 0xBB8);
    SDA(0x7764) = ns_ticks(t, 0xF618);
    SDA(0x7780) = 0;
    SDA(0x7778) = 0;
    SDA(0x7770) = 0;
    SDA(0x7768) = 0;
    SDA(0x7760) = 0;
    AICR = (AICR & ~0x20u) | 0x20;
    AIVR = AIVR & ~0xFF00u;
    AIVR = AIVR & ~0xFFu;
    AIIT = 0;
    func_8009AD48(1);
    func_8009AC54(0);
    __AIS_Callback = 0;
    __AID_Callback = 0;
    __CallbackStack = stack;
    func_8008B0AC(5, 0x8009B06Cu);
    func_8008B4B0(0x04000000u);
    func_8008B0AC(8, 0x8009AFF0u);
    func_8008B4B0(0x00800000u);
    __AI_init_flag = 1;
}

void func_8009AFF0(int intr, void *ctx) {   // __AIDHandler
    uint8_t tmp[0x2C8];
    AICR = AICR | 8;
    func_8008A560(tmp);
    func_8008A398(tmp);
    void (*cb)(uint32_t) = (void (*)(uint32_t))__AIS_Callback;
    if (cb)
        cb(AISCNT);
    func_8008A560(tmp);
    func_8008A398(ctx);
}

void func_8009B06C(int intr, void *ctx) {   // __AIDSPHandler
    uint8_t tmp[0x2C8];
    DSP_CSR = (uint16_t)((DSP_CSR & 0xFF5F) | 8);
    func_8008A560(tmp);
    func_8008A398(tmp);
    uint32_t cb = __AID_Callback;
    if (cb != 0 && __AID_Active == 0) {
        __AID_Active = 1;
        if (__CallbackStack != 0)
            func_8009B118(cb);
        else
            ((void (*)(void))cb)();
        __AID_Active = 0;
    }
    func_8008A560(tmp);
    func_8008A398(ctx);
}
}
