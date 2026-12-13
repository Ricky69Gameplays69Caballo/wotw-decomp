// Dolphin EXI.c: __EXIProbe (0x8008F6E4, func_8008F6E4) and the EXT interrupt handler (0x8008FD90, asm_region_8008FD90).
#include <stdint.h>
extern "C" {
typedef int64_t OSTime;
struct EXIControl { void *exiCallback; void *tcCallback; void *extCallback; volatile uint32_t state; int32_t immLen; uint8_t *immBuf; uint32_t dev; int32_t items; uint32_t idTime; uint8_t pad[0x1C]; };
int func_8008B060(void);
int func_8008B088(int);
OSTime func_8008E848(void);
OSTime func_8007FF50(OSTime, OSTime);
void func_8008A560(void *);
void func_8008A398(void *);
#define Ecb ((EXIControl *)0x801EE120u)
#define __EXIRegs ((volatile uint32_t *)0xCC006800u)
#define ProbeTime ((int32_t *)0x800030C0u)

int func_8008F6E4(int chan) {
    EXIControl *exi = &Ecb[chan];
    int rc;
    int enabled;
    uint32_t stat;
    if (chan == 2) return 1;
    rc = 1;
    enabled = func_8008B060();
    stat = __EXIRegs[chan * 5];
    if (!(exi->state & 8)) {
        if (stat & 0x800) {
            __EXIRegs[chan * 5] = (__EXIRegs[chan * 5] & 0x7F5) | 0x800;
            exi->idTime = 0;
            ProbeTime[chan] = 0;
        }
        if (stat & 0x1000) {
            uint32_t ms = (*(volatile uint32_t *)0x800000F8u / 4) / 1000 * 0 + ((uint32_t)(((uint64_t)0x10624DD3u * (*(volatile uint32_t *)0x800000F8u >> 2)) >> 32) >> 6);
            OSTime t = func_8008E848();
            t = func_8007FF50(t, ms);
            t = func_8007FF50(t, 100);
            int32_t now = (int32_t)t + 1;
            if (ProbeTime[chan] == 0) ProbeTime[chan] = now;
            if (now - ProbeTime[chan] < 3) rc = 0;
        } else {
            exi->idTime = 0;
            ProbeTime[chan] = 0;
            rc = 0;
        }
    } else if (!(stat & 0x1000) || (stat & 0x800)) {
        exi->idTime = 0;
        ProbeTime[chan] = 0;
        rc = 0;
    }
    func_8008B088(enabled);
    return rc;
}

void asm_region_8008FD90(int16_t exception, void *context) {
    uint8_t tmp[0x2C8];
    int chan = (exception - 9) / 3;
    void (*cb)(int, void *);
    __EXIRegs[chan * 5] = (__EXIRegs[chan * 5] & 0x7F5) | 2;
    cb = (void (*)(int, void *))Ecb[chan].exiCallback;
    if (cb) {
        func_8008A560(tmp);
        func_8008A398(tmp);
        cb(chan, context);
        func_8008A560(tmp);
        func_8008A398(context);
    }
}
}
