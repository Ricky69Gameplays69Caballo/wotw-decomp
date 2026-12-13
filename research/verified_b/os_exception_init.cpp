// Dolphin OS OSException.c: OSExceptionInit (0x80088B60) - installs the exception vector stubs.
#include <stdint.h>
extern "C" {

void func_800928AC(const char *fmt, ...);                 // DBPrintf
void *func_800827D0(void *dst, const void *src, uint32_t n);   // memcpy
void func_80089D80(void *addr, uint32_t len);             // DCFlushRangeNoSync
void func_80089DD8(void *addr, uint32_t len);             // ICInvalidateRange
int func_80092890(int exception);                         // __DBIsExceptionMarked
void func_80088E08(int exception, void *handler);         // __OSSetExceptionHandler

#define SYNC() __asm__ volatile("sync" ::: "memory")
#define STR(off) ((const char *)(0x801843A8u + (off)))

#define OS_EVSTART ((void *)0x80088E38u)                  // OSExceptionVector
#define OS_EVEND ((void *)0x80088ED0u)
#define OS_DBVECTOR ((void *)0x80088DE0u)
#define OS_DBVECTOR_END ((void *)0x80088E04u)
#define OS_DBJUMP ((uint32_t *)0x80088E90u)               // the instruction slot patched per exception
#define OS_DEFAULT_HANDLER ((void *)0x80088ED4u)          // OSDefaultExceptionHandler
#define OSExceptionTable ((uint32_t *)0x801844CCu)        // physical addresses of the 15 vectors
#define BI2DebugFlagPtr (*reinterpret_cast<uint32_t **>(0x802613A0u - 0x79FCu))
#define __OSEVSetNumber (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x79DCu))

void OSExceptionInit(void) {
    uint32_t exception;
    uint32_t i;
    uint32_t size;
    uint32_t *opcode = (uint32_t *)0x80088EA0u;
    uint32_t oldOpcode = *opcode;
    uint32_t *dest;
    uint32_t *dbDest = (uint32_t *)0x80000060u;
    uint32_t vectorSize = (uint32_t)((char *)OS_EVEND - (char *)OS_EVSTART);
    uint32_t dbSize = (uint32_t)((char *)0x80088E04u - (char *)OS_DBVECTOR);

    if (*dbDest == 0) {
        func_800928AC(STR(0x160));
        func_800827D0(dbDest, OS_DBVECTOR, dbSize);
        func_80089D80(dbDest, dbSize);
        SYNC();
        func_80089DD8(dbDest, dbSize);
    }

    size = (uint32_t)((char *)0x80088E08u - (char *)OS_DBVECTOR_END);
    for (exception = 0; (uint8_t)exception < 15; exception++) {
        uint32_t *table = OSExceptionTable + (uint8_t)exception;
        if (BI2DebugFlagPtr && *BI2DebugFlagPtr >= 2 && func_80092890(exception)) {
            func_800928AC(STR(0x17C), (uint8_t)exception);
            continue;
        }
        *opcode = oldOpcode | (uint8_t)exception;
        if (func_80092890(exception)) {
            func_800928AC(STR(0x1AC), (uint8_t)exception);
            func_800827D0(OS_DBJUMP, OS_DBVECTOR_END, size);
        } else {
            for (i = 0; i < (size + 3) / 4; i++) OS_DBJUMP[i] = 0x60000000;      /* fill the slot with nops */
        }
        dest = (uint32_t *)((char *)*table + 0x80000000u);
        func_800827D0(dest, OS_EVSTART, vectorSize);
        func_80089D80(dest, vectorSize);
        SYNC();
        func_80089DD8(dest, vectorSize);
    }

    __OSEVSetNumber = 0x80003000u;
    for (exception = 0; (uint8_t)exception < 15; exception++) func_80088E08(exception, OS_DEFAULT_HANDLER);
    *opcode = oldOpcode;
    func_800928AC(STR(0x1DC));
}
}
