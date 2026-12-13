// Dolphin EXI: EXISync (0x8008F3D4).
#include <stdint.h>
extern "C" {

struct EXIControl {                 // 0x40 bytes per channel at 0x801EE120
    void *exiCallback;              // +0x00
    void *tcCallback;               // +0x04
    void *extCallback;              // +0x08
    volatile uint32_t state;        // +0x0C
    int32_t immLen;                 // +0x10
    uint8_t *immBuf;                // +0x14
    uint32_t dev;                   // +0x18
    int32_t items;                  // +0x1C
    uint8_t pad[0x20];
};

int func_8008B060(void);            // OSDisableInterrupts
int func_8008B088(int);             // OSRestoreInterrupts
uint32_t func_80088F80(void);       // __OSGetDIConfig
uint32_t func_800885FC(void);       // OSGetConsoleType

#define Ecb ((EXIControl *)0x801EE120u)
#define __EXIRegs ((volatile uint32_t *)0xCC006800u)

int EXISync(int chan) {
    EXIControl *exi = &Ecb[chan];
    int rc = 0;
    int enabled;
    int i;

    while (exi->state & 4) {
        if (__EXIRegs[chan * 5 + 3] & 1) continue;
        enabled = func_8008B060();
        if (exi->state & 4) {
            if (exi->state & 3) {
                if ((exi->state & 2) && exi->immLen > 0) {
                    uint32_t data = __EXIRegs[chan * 5 + 4];
                    uint8_t *buf = exi->immBuf;
                    for (i = 0; i < exi->immLen; i++) *buf++ = data >> ((3 - i) * 8);
                }
                exi->state &= ~3u;
            }
            if (func_80088F80() != 0xFF || (func_800885FC() & 0xF0000000u) == 0x20000000u || exi->immLen != 4 ||
                (__EXIRegs[chan * 5] & 0x70) ||
                (__EXIRegs[chan * 5 + 4] != 0x01010000u && __EXIRegs[chan * 5 + 4] != 0x05070000u && __EXIRegs[chan * 5 + 4] != 0x04220001u) ||
                *(volatile uint16_t *)0x800030E6u == 0x8200)
                rc = 1;
        }
        func_8008B088(enabled);
        break;
    }
    return rc;
}
}
