// Dolphin EXI: EXIImm (0x8008EFEC, named func_8008EFEC).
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

int func_8008B060(void);                                // OSDisableInterrupts
int func_8008B088(int);                                 // OSRestoreInterrupts
uint32_t func_8008B4B0(uint32_t);                       // __OSUnmaskInterrupts
int func_8008F620(int chan, int e, int t, int x);       // EXIClearInterrupts
int func_8008F3D4(int chan);                            // EXISync
int func_8008EFEC(int chan, void *buf, int len, uint32_t type, void *cb);

#define Ecb ((EXIControl *)0x801EE120u)
#define __EXIRegs ((volatile uint32_t *)0xCC006800u)

int func_8008EFEC(int chan, void *buf, int len, uint32_t type, void *callback) {
    EXIControl *exi = &Ecb[chan];
    int enabled;
    enabled = func_8008B060();
    if ((exi->state & 3) || !(exi->state & 4)) {
        func_8008B088(enabled);
        return 0;
    }
    exi->tcCallback = callback;
    if (exi->tcCallback) {
        func_8008F620(chan, 0, 1, 0);
        func_8008B4B0(0x200000u >> (3 * chan));
    }
    exi->state |= 2;
    if (type != 0) {
        uint32_t data = 0;
        int i;
        for (i = 0; i < len; i++) data |= ((uint8_t *)buf)[i] << ((3 - i) * 8);
        __EXIRegs[chan * 5 + 4] = data;
    }
    exi->immBuf = (uint8_t *)buf;
    exi->immLen = (type != 1) ? len : 0;
    __EXIRegs[chan * 5 + 3] = (type << 2) | 0x01 | ((len - 1) << 4);
    func_8008B088(enabled);
    return 1;
}
}

