// Dolphin SI.c: SIRegisterPollingHandler (0x800915DC), SIInit (0x8009179C), __SITransfer (0x80091850, func_80091850).
#include <stdint.h>
extern "C" {

struct SIControl { uint8_t pad[0x44]; int32_t chan; uint32_t poll; uint32_t inputBytes; void *input; void *callback; };
struct SIPacket { int32_t chan; uint8_t pad[0x1C]; };

int func_8008B060(void);                   // OSDisableInterrupts
int func_8008B088(int);                    // OSRestoreInterrupts
void func_80091544(int);                   // SIEnablePollingInterrupt
void func_80088F94(uint32_t);              // OSRegisterVersion
void func_80092708(uint32_t);              // SISetSamplingRate
void func_8008B0AC(int, void *);           // __OSSetInterruptHandler
uint32_t func_8008B4B0(uint32_t);          // __OSUnmaskInterrupts
uint32_t func_80092298(int);               // SIGetType

#define Si (*reinterpret_cast<SIControl *>(0x80185CE8u))
#define Packet ((SIPacket *)0x801EE1E0u)
#define RDSTHandler ((void **)0x801EE380u)
#define __SIRegs ((volatile uint32_t *)0xCC006400u)

int SIRegisterPollingHandler(void *handler) {
    int enabled;
    int i;
    enabled = func_8008B060();
    for (i = 0; i < 4; ++i) {
        if (RDSTHandler[i] == handler) {
            func_8008B088(enabled);
            return 1;
        }
    }
    for (i = 0; i < 4; ++i) {
        if (RDSTHandler[i] == 0) {
            RDSTHandler[i] = handler;
            func_80091544(1);
            func_8008B088(enabled);
            return 1;
        }
    }
    func_8008B088(enabled);
    return 0;
}

void SIInit(void) {
    func_80088F94(*reinterpret_cast<uint32_t *>(0x802613A0u - 0x7E68u));
    Packet[3].chan = Packet[2].chan = Packet[1].chan = Packet[0].chan = -1;
    Si.poll = 0;
    func_80092708(0);
    while (__SIRegs[13] & 1) {}
    __SIRegs[13] = 0x80000000u;
    func_8008B0AC(0x14, (void *)0x80091200u);       // SIInterruptHandler
    func_8008B4B0(0x800);
    func_80092298(0);
    func_80092298(1);
    func_80092298(2);
    func_80092298(3);
}

int func_80091850(int32_t chan, void *output, uint32_t outputBytes, void *input, uint32_t inputBytes, void *callback) {
    int enabled;
    uint32_t rLen;
    uint32_t i;
    uint32_t sr;
    uint32_t comcsr;
    uint32_t out, in;

    enabled = func_8008B060();
    if (Si.chan != -1) {
        func_8008B088(enabled);
        return 0;
    }
    sr = __SIRegs[14];
    sr &= ((int32_t)0x0F000000 >> (8 * chan));
    __SIRegs[14] = sr;
    Si.chan = chan;
    Si.callback = callback;
    Si.inputBytes = inputBytes;
    Si.input = input;
    rLen = (outputBytes + 3) / 4;
    for (i = 0; i < rLen; ++i) __SIRegs[32 + i] = ((uint32_t *)output)[i];
    comcsr = __SIRegs[13];
    comcsr |= 0x80000000u;                                                 // tcint
    comcsr = (comcsr & ~0x40000000u) | (callback ? 0x40000000u : 0);       // tcintmsk
    out = (outputBytes == 0x80) ? 0 : outputBytes;
    comcsr = (comcsr & ~0x007F0000u) | ((out & 0x7F) << 16);              // outlngth
    in = (inputBytes == 0x80) ? 0 : inputBytes;
    comcsr = (comcsr & ~0x00007F00u) | ((in & 0x7F) << 8);                // inlngth
    comcsr = (comcsr & ~0x6u) | (((uint32_t)chan << 1) & 6);              // channel
    comcsr |= 1;                                                           // tstart
    __SIRegs[13] = comcsr;
    func_8008B088(enabled);
    return 1;
}
}
