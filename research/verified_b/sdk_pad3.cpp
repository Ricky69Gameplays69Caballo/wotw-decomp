// Dolphin SDK Pad.c, status decoding and housekeeping (0x8009A0A8..0x8009AA4C): PADSetSpec, SPEC0_MakeStatus,
// SPEC1_MakeStatus, SPEC2_MakeStatus (analog-mode unpacking, barrel detection, origin clamping), the OnReset reset
// function, SamplingHandler, PADSetSamplingCallback and __PADDisableRecalibration. PADStatus: button u16 +0, stickX
// +2, stickY +3, substickX +4, substickY +5, triggerL +6, triggerR +7, analogA +8, analogB +9.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define ResettingChan SDA(0x7DAC)
#define AnalogMode SDA(0x7DA4)
#define Spec SDA(0x7DA0)
#define MakeStatus SDA(0x7D9C)
#define ResettingBits SDA(0x77C0)
#define BarrelBits SDA(0x77AC)
#define SamplingCallback SDA(0x77A4)
#define Recalibrated SDA(0x77A0)
#define TYPE 0x801EF720u
#define ORIGIN 0x801EF730u
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SB(a) (*(volatile int8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

typedef void (*SamplingFn)(void);

extern "C" {
int func_8008B060(void);                         // OSDisableInterrupts
int func_8008B088(int level);                    // OSRestoreInterrupts
void func_8008A560(void *ctx);                   // OSClearContext
void func_8008A398(void *ctx);                   // OSSetCurrentContext
int func_80090EA8(void);                         // SIBusy
int func_800915DC(uint32_t handler);             // SIRegisterPollingHandler
int func_800916A8(uint32_t handler);             // SIUnregisterPollingHandler
int func_800999C0(uint32_t mask);                // PADRecalibrate

void func_8009A0A8(uint32_t spec) {   // PADSetSpec
    SDA(0x779C) = 0;
    switch ((int32_t)spec) {
    case 0:
        MakeStatus = 0x8009A108u;
        break;
    case 1:
        MakeStatus = 0x8009A27Cu;
        break;
    case 2:
    case 3:
    case 4:
    case 5:
        MakeStatus = 0x8009A3F0u;
        break;
    }
    Spec = spec;
}

static inline void finishOld(uint32_t st, uint32_t data) {
    SB(st + 2) = (int8_t)(W(data + 4) >> 16);
    SB(st + 3) = (int8_t)(W(data + 4) >> 24);
    SB(st + 4) = (int8_t)W(data + 4);
    SB(st + 5) = (int8_t)(W(data + 4) >> 8);
    B(st + 6) = (uint8_t)(W(data) >> 8);
    B(st + 7) = (uint8_t)W(data);
    B(st + 8) = 0;
    B(st + 9) = 0;
    if (B(st + 6) >= 0xAA)
        H(st) |= 0x40;
    if (B(st + 7) >= 0xAA)
        H(st) |= 0x20;
    B(st + 2) -= 0x80;
    B(st + 3) -= 0x80;
    B(st + 4) -= 0x80;
    B(st + 5) -= 0x80;
}

void func_8009A108(int chan, uint32_t st, uint32_t data) {   // SPEC0_MakeStatus
    H(st) = 0;
    H(st) |= (W(data) & 0x00080000u) ? 0x100 : 0;
    H(st) |= (W(data) & 0x00200000u) ? 0x200 : 0;
    H(st) |= (W(data) & 0x01000000u) ? 0x400 : 0;
    H(st) |= (W(data) & 0x00010000u) ? 0x800 : 0;
    H(st) |= (W(data) & 0x00100000u) ? 0x1000 : 0;
    finishOld(st, data);
}

void func_8009A27C(int chan, uint32_t st, uint32_t data) {   // SPEC1_MakeStatus
    H(st) = 0;
    H(st) |= (W(data) & 0x00800000u) ? 0x100 : 0;
    H(st) |= (W(data) & 0x01000000u) ? 0x200 : 0;
    H(st) |= (W(data) & 0x00200000u) ? 0x400 : 0;
    H(st) |= (W(data) & 0x00100000u) ? 0x800 : 0;
    H(st) |= (W(data) & 0x02000000u) ? 0x1000 : 0;
    finishOld(st, data);
}

static inline int8_t ClampS8(int8_t var, int8_t org) {
    if (org > 0) {
        int8_t min = (int8_t)(org - 0x80);
        if (var < min)
            var = min;
    } else if (org < 0) {
        int8_t max = (int8_t)(org + 0x7F);
        if (max < var)
            var = max;
    }
    return (int8_t)(var - org);
}

static inline uint8_t ClampU8(uint8_t var, uint8_t org) {
    if (var < org)
        var = org;
    return (uint8_t)(var - org);
}

void func_8009A3F0(int chan, uint32_t st, uint32_t data) {   // SPEC2_MakeStatus
    H(st) = (uint16_t)((W(data) >> 16) & 0x3FFF);
    SB(st + 2) = (int8_t)(W(data) >> 8);
    SB(st + 3) = (int8_t)W(data);
    switch (AnalogMode & 0x700) {
    case 0x000:
    case 0x500:
    case 0x600:
    case 0x700:
        SB(st + 4) = (int8_t)(W(data + 4) >> 24);
        SB(st + 5) = (int8_t)(W(data + 4) >> 16);
        B(st + 6) = (uint8_t)((W(data + 4) >> 8) & 0xF0);
        B(st + 7) = (uint8_t)((W(data + 4) >> 4) & 0xF0);
        B(st + 8) = (uint8_t)(W(data + 4) & 0xF0);
        B(st + 9) = (uint8_t)((W(data + 4) << 4) & 0xF0);
        break;
    case 0x100:
        SB(st + 4) = (int8_t)((W(data + 4) >> 24) & 0xF0);
        SB(st + 5) = (int8_t)((W(data + 4) >> 20) & 0xF0);
        B(st + 6) = (uint8_t)(W(data + 4) >> 16);
        B(st + 7) = (uint8_t)(W(data + 4) >> 8);
        B(st + 8) = (uint8_t)(W(data + 4) & 0xF0);
        B(st + 9) = (uint8_t)((W(data + 4) << 4) & 0xF0);
        break;
    case 0x200:
        SB(st + 4) = (int8_t)((W(data + 4) >> 24) & 0xF0);
        SB(st + 5) = (int8_t)((W(data + 4) >> 20) & 0xF0);
        B(st + 6) = (uint8_t)((W(data + 4) >> 16) & 0xF0);
        B(st + 7) = (uint8_t)((W(data + 4) >> 12) & 0xF0);
        B(st + 8) = (uint8_t)(W(data + 4) >> 8);
        B(st + 9) = (uint8_t)W(data + 4);
        break;
    case 0x300:
        SB(st + 4) = (int8_t)(W(data + 4) >> 24);
        SB(st + 5) = (int8_t)(W(data + 4) >> 16);
        B(st + 6) = (uint8_t)(W(data + 4) >> 8);
        B(st + 7) = (uint8_t)W(data + 4);
        B(st + 8) = 0;
        B(st + 9) = 0;
        break;
    case 0x400:
        SB(st + 4) = (int8_t)(W(data + 4) >> 24);
        SB(st + 5) = (int8_t)(W(data + 4) >> 16);
        B(st + 6) = 0;
        B(st + 7) = 0;
        B(st + 8) = (uint8_t)(W(data + 4) >> 8);
        B(st + 9) = (uint8_t)W(data + 4);
        break;
    }
    B(st + 2) -= 0x80;
    B(st + 3) -= 0x80;
    B(st + 4) -= 0x80;
    B(st + 5) -= 0x80;
    uint32_t bit = 0x80000000u >> chan;
    if ((W(TYPE + chan * 4) & 0xFFFF0000u) == 0x09000000u && !(H(st) & 0x80)) {
        BarrelBits |= bit;
        B(st + 2) = 0;
        B(st + 3) = 0;
        B(st + 4) = 0;
        B(st + 5) = 0;
        return;
    }
    BarrelBits &= ~bit;
    uint32_t o = ORIGIN + chan * 12;
    SB(st + 2) = ClampS8(SB(st + 2), SB(o + 2));
    SB(st + 3) = ClampS8(SB(st + 3), SB(o + 3));
    SB(st + 4) = ClampS8(SB(st + 4), SB(o + 4));
    SB(st + 5) = ClampS8(SB(st + 5), SB(o + 5));
    B(st + 6) = ClampU8(B(st + 6), B(o + 6));
    B(st + 7) = ClampU8(B(st + 7), B(o + 7));
}

uint32_t func_8009A97C(uint32_t cb);

int func_8009A860(int final) {   // OnReset
    if (SamplingCallback)
        func_8009A97C(0);
    if (final) {
        Recalibrated = 0;
        return 1;
    }
    int sync = 0;
    if (ResettingBits == 0 && ResettingChan == 32 && !func_80090EA8())
        sync = 1;
    if (!Recalibrated && sync) {
        Recalibrated = func_800999C0(0xF0000000u);
        return 0;
    }
    return sync;
}

void func_8009A91C(int16_t interrupt, uint32_t context) {   // SamplingHandler
    uint8_t ctx[0x2C8];
    if (SamplingCallback) {
        func_8008A560(ctx);
        func_8008A398(ctx);
        ((SamplingFn)SamplingCallback)();
        func_8008A560(ctx);
        func_8008A398((void *)context);
    }
}

uint32_t func_8009A97C(uint32_t cb) {   // PADSetSamplingCallback
    uint32_t prev = SamplingCallback;
    SamplingCallback = cb;
    if (cb)
        func_800915DC(0x8009A91Cu);
    else
        func_800916A8(0x8009A91Cu);
    return prev;
}

int func_8009A9D0(int disable) {   // __PADDisableRecalibration
    int level = func_8008B060();
    int prev = (B(0x800030E3u) & 0x40) ? 1 : 0;
    B(0x800030E3u) &= ~0x40;
    if (disable)
        B(0x800030E3u) |= 0x40;
    func_8008B088(level);
    return prev;
}
}
