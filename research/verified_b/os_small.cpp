// Dolphin OS small routines: __terminate (0x80088114), __OSModuleInit (0x8008B8CC), __OSInitSystemCall (0x8008CE28).
#include <stdint.h>
extern "C" {

void *func_800827D0(void *dst, const void *src, uint32_t n);   // memcpy
void func_80089D80(void *addr, uint32_t len);                 // DCFlushRangeNoSync
void func_80089DD8(void *addr, uint32_t len);                 // ICInvalidateRange

#define __terminate_func (*reinterpret_cast<void (**)(void)>(0x801843A0u))

void __terminate(void) { __terminate_func(); }

void __OSModuleInit(void) {
    *(uint32_t *)0x800030CCu = 0;              // module queue tail
    *(uint32_t *)0x800030C8u = 0;              // module queue head
    *(uint32_t *)0x800030D0u = 0;              // module string table
}

void __OSInitSystemCall(void) {
    void *addr = (void *)0x80000C00u;          // system call exception vector
    func_800827D0(addr, (void *)0x8008CE08u, 0x8008CE24u - 0x8008CE08u);   // __OSSystemCallVectorStart .. End
    func_80089D80(addr, 0x100);
    __asm__ volatile("sync" ::: "memory");
    func_80089DD8(addr, 0x100);
}
}
