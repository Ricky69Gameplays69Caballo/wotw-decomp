// Dolphin SI.c: CompleteTransfer (0x80090F04, func_80090F04).
#include <stdint.h>
extern "C" {
typedef int64_t OSTime;

struct SIControl {                   // Si at 0x80185CE8
    uint8_t pad[0x44];
    int32_t chan;                    // +0x44
    uint32_t poll;                   // +0x48
    uint32_t inputBytes;             // +0x4C
    uint8_t *input;                  // +0x50
    void *callback;                  // +0x54
    uint32_t type[4];                // +0x58 (Type[] in the SDK, kept next to the control block)
};

OSTime func_8008E868(void);          // __OSGetSystemTime

#define Si (*reinterpret_cast<SIControl *>(0x80185CE8u))
#define __SIRegs ((volatile uint32_t *)0xCC006400u)
#define XferTime ((OSTime *)0x801EE320u)
#define TypeTime ((OSTime *)0x801EE300u)

uint32_t func_80090F04(void) {
    uint32_t sr;
    uint32_t i;
    uint32_t rLen;
    uint8_t *input;

    uint32_t comcsr = __SIRegs[13];                  /* the original loads COMCSR before SISR */
    sr = __SIRegs[14];
    __SIRegs[13] = (comcsr | 0x80000000u) & ~1u;
    if (Si.chan != -1) {
        XferTime[Si.chan] = func_8008E868();
        input = Si.input;
        rLen = Si.inputBytes / 4;
        for (i = 0; i < rLen; i++) {
            *(uint32_t *)input = __SIRegs[32 + i];
            input += 4;
        }
        rLen = Si.inputBytes & 3;
        if (rLen) {
            uint32_t temp = __SIRegs[32 + i];
            for (i = 0; i < rLen; i++) *input++ = (uint8_t)(temp >> ((3 - i) * 8));
        }
        if (__SIRegs[13] & 0x20000000u) {
            sr >>= 8 * (3 - Si.chan);
            sr &= 0xF;
            if ((sr & 8) && !(Si.type[Si.chan] & 0x80)) Si.type[Si.chan] = 8;
            if (sr == 0) sr = 4;
        } else {
            TypeTime[Si.chan] = func_8008E868();
            sr = 0;
        }
        Si.chan = -1;
    }
    return sr;
}
}
