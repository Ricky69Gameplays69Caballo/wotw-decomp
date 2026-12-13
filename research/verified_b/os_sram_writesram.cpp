// Dolphin OS RTC/SRAM: WriteSram (0x8008C3EC). Locks EXI channel 0 / device 1 (retrying later through the sync
// callback 0x8008C38C), selects the RTC at 8 MHz, sends the write command for the SRAM offset and the data, and
// returns whether every step succeeded.
#include <stdint.h>

extern "C" {
void func_8008C38C(void);                                       // deferred SRAM sync (os_sram_write.cpp)
int func_80090314(int chan, int dev, void (*unlocked)(void));   // EXILock
int func_80090408(int chan);                                    // EXIUnlock
int func_8008FB54(int chan, int dev, int freq);                 // EXISelect
int func_8008FC80(int chan);                                    // EXIDeselect
int func_8008EFEC(int chan, void *buf, int len, int type, void *cb);   // EXIImm
int func_8008F3D4(int chan);                                    // EXISync
int func_8008F248(int chan, void *buf, int len, int type);      // EXIImmEx
}
extern "C" int func_8008C3EC(uint8_t *buf, uint32_t offset, int size) {
    uint32_t cmd;
    int err;
    if (!func_80090314(0, 1, func_8008C38C))
        return 0;
    if (!func_8008FB54(0, 1, 3)) {
        func_80090408(0);
        return 0;
    }
    cmd = ((offset << 6) + 0x100) | 0xA0000000u;
    err = !func_8008EFEC(0, &cmd, 4, 1, 0);
    err |= !func_8008F3D4(0);
    err |= !func_8008F248(0, buf, size, 1);
    err |= !func_8008FC80(0);
    func_80090408(0);
    return !err;
}
