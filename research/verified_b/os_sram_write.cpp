// Dolphin OS RTC/SRAM writes. 0x8008C36C forwards to 0x8008C0D4. 0x8008C38C is the EXI-unlock callback that retries
// a deferred SRAM sync: it writes the dirty tail of the SRAM control block (0x801ED6A0, dirty offset +0x40) and marks
// it clean (+0x40 = 64) on success (+0x4C). WriteSram (0x8008C3EC) locks EXI channel 0 / device 1 (with that callback),
// selects the RTC at 8 MHz, sends the write command for the SRAM offset and the data, and returns whether every step
// succeeded.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SCB 0x801ED6A0u

extern "C" {
uint32_t func_8008C0D4(void);
int func_80090314(int chan, int dev, void (*unlocked)(void));   // EXILock
int func_80090408(int chan);                                    // EXIUnlock
int func_8008FB54(int chan, int dev, int freq);                 // EXISelect
int func_8008FC80(int chan);                                    // EXIDeselect
int func_8008EFEC(int chan, void *buf, int len, int type, void *cb);   // EXIImm
int func_8008F3D4(int chan);                                    // EXISync
int func_8008F248(int chan, void *buf, int len, int type);      // EXIImmEx
int func_8008C3EC(uint8_t *buf, uint32_t offset, int size);
}

extern "C" uint32_t func_8008C36C(void) {
    return func_8008C0D4();
}

extern "C" void func_8008C38C(void) {
    uint32_t off = W(SCB + 0x40);
    W(SCB + 0x4C) = func_8008C3EC((uint8_t *)(SCB + off), off, 0x40 - off);
    if (W(SCB + 0x4C) != 0)
        W(SCB + 0x40) = 0x40;
}
