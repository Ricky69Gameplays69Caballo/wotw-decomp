// Dolphin OS OS.c: ClearArena (0x80088624).
#include <stdint.h>
extern "C" {

uint32_t func_8008BFB0(void);                            // OSGetResetCode
uint32_t func_80089A2C(void);                            // OSGetArenaHi
uint32_t func_80089A34(void);                            // OSGetArenaLo
void *func_80082874(uint32_t dst, int value, uint32_t n);   // memset

#define __OSSavedRegionEnd (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x79D4u))
#define __OSSavedRegionStart (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x79D8u))

static void clear_all(void) {                            // memset(OSGetArenaLo(), 0, OSGetArenaHi() - OSGetArenaLo())
    uint32_t size = func_80089A2C();
    size -= func_80089A34();
    func_80082874(func_80089A34(), 0, size);
}

void ClearArena(void) {
    if (func_8008BFB0() != 0x80000000u) {
        __OSSavedRegionEnd = 0;
        __OSSavedRegionStart = 0;
        clear_all();
        return;
    }
    uint32_t end = *(uint32_t *)0x812FDFF0u;
    uint32_t start = *(uint32_t *)0x812FDFECu;
    __OSSavedRegionEnd = end;
    __OSSavedRegionStart = start;
    if (end == 0) {
        clear_all();
        return;
    }
    if (func_80089A34() >= __OSSavedRegionEnd) return;
    if (func_80089A2C() <= __OSSavedRegionEnd) {
        clear_all();
        return;
    }
    uint32_t n = __OSSavedRegionEnd - func_80089A34();
    func_80082874(func_80089A34(), 0, n);
    uint32_t s = __OSSavedRegionStart;
    if (func_80089A2C() > s) {
        uint32_t hi = func_80089A2C();
        func_80082874(s, 0, hi - s);
    }
}
}
