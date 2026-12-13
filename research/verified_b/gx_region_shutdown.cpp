// Dolphin GX GXInit.c helpers before GXInit: __GXDefaultTexRegionCallback (0x800A8F64: picks the cached / mipmap /
// colour-index TMEM region by texture format), __GXDefaultTlutRegionCallback (0x800A9060) and the OS shutdown
// hook __GXShutdown (0x800A9084: waits until the PE token counter has been stable for 10 ticks, or on the final
// call drops the callbacks, flushes the write-gather pipe and aborts the FIFO).
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define gx SDA(0x68F8)
#define __peReg (*(volatile uint16_t *volatile *)(0x802613A0u - 0x767Cu))
#define __cpReg (*(volatile uint16_t *volatile *)(0x802613A0u - 0x7684u))
#define peCount SDA(0x7678)
#define timeHi SDA(0x7670)
#define timeLo SDA(0x766C)
#define calledOnce SDA(0x7668)

extern "C" {
int func_800A7748(void *tex);          // GXGetTexObjFmt
uint32_t func_800A7750(void *tex);     // GXGetTexObjMipMap (returns u8)
uint64_t func_8008E848(void);          // OSGetTime
void func_800A3FF8(void *cb);          // GXSetBreakPtCallback
void func_800A5AF0(void *cb);          // GXSetDrawSyncCallback
void func_800A5BBC(void *cb);          // GXSetDrawDoneCallback
void func_800883F8(void);              // PPCSync
void func_800A56B8(void);              // __GXAbort

uint32_t func_800A8F64(void *tex, int map) {
    int fmt = func_800A7748(tex);
    uint32_t mip = (uint32_t)func_800A7750(tex) & 0xFF;    // MWCC re-masks the u8 result
    int id = map % 8;
    switch (fmt) {
    case 6:
        if (mip)
            return gx + 0x308 + id * 16;
        return gx + 0x288 + id * 16;
    case 8:
    case 9:
    case 10:
        return gx + 0x208 + id * 16;
    default:
        if (mip)
            return gx + 0x288 + id * 16;
        return gx + 0x208 + id * 16;
    }
}

uint32_t func_800A9060(uint32_t idx) {
    if (idx >= 0x14)
        return 0;
    return gx + 0x388 + idx * 16;
}

int func_800A9084(int final) {
    if (!final) {
        if (calledOnce == 0) {
            volatile uint16_t *pe = __peReg;
            uint16_t hi = pe[0x27], prev, lo;
            do {
                prev = hi;
                hi = pe[0x27];
                lo = pe[0x28];
            } while (hi != prev);
            peCount = (uint32_t)hi << 16 | lo;
            uint64_t t = func_8008E848();
            timeLo = (uint32_t)t;
            timeHi = (uint32_t)(t >> 32);
            calledOnce = 1;
            return 0;
        }
        uint64_t now = func_8008E848();
        volatile uint16_t *pe = __peReg;
        uint16_t hi = pe[0x27], prev, lo;
        do {
            prev = hi;
            hi = pe[0x27];
            lo = pe[0x28];
        } while (hi != prev);
        uint64_t last = (uint64_t)timeHi << 32 | timeLo;
        uint32_t count = (uint32_t)hi << 16 | lo;
        if ((int64_t)(now - last) < 10)
            return 0;
        if (count != peCount) {
            timeLo = (uint32_t)now;
            timeHi = (uint32_t)(now >> 32);
            peCount = count;
            return 0;
        }
        return 1;
    }
    func_800A3FF8(0);
    func_800A5AF0(0);
    func_800A5BBC(0);
    for (int i = 0; i < 8; i++)
        *(volatile uint32_t *)0xCC008000u = 0;
    func_800883F8();
    __cpReg[1] = 0;
    __cpReg[2] = 3;
    *(volatile uint8_t *)(gx + 0x5AA) = 1;
    func_800A56B8();
    return 1;
}
}
