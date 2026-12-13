// Dolphin OS OSInterrupt.c: __OSInterruptInit (0x8008B0DC), SetInterruptMask (0x8008B150), __OSMaskInterrupts (0x8008B428),
// __OSUnmaskInterrupts (0x8008B4B0), __OSDispatchInterrupt (0x8008B538).
#include <stdint.h>
extern "C" {

typedef int64_t OSTime;
struct OSContextView { uint8_t pad[0x198]; uint32_t srr0; };
typedef void (*OSInterruptHandler)(int16_t interrupt, OSContextView *context);

int func_8008B060(void);                        // OSDisableInterrupts
void func_8008B088(int);                        // OSRestoreInterrupts
void *func_80082874(void *dst, int v, uint32_t n);   // memset
void func_80088E08(int exception, void *handler);    // __OSSetExceptionHandler
void func_8008A480(OSContextView *);            // OSLoadContext
void func_8008D004(void);                       // OSDisableScheduler
void func_8008D044(void);                       // OSEnableScheduler
void func_8008D510(void);                       // __OSReschedule
OSTime func_8008E848(void);                     // OSGetTime
uint32_t func_8008B150(uint32_t mask, uint32_t current);   // SetInterruptMask (called through its address as in the original)
uint32_t func_8008B428(uint32_t mask);          // __OSMaskInterrupts

#define __PIRegs ((volatile uint32_t *)0xCC003000u)
#define __MEMRegs ((volatile uint16_t *)0xCC004000u)
#define __DSPRegs ((volatile uint16_t *)0xCC005000u)
#define __EXIRegs ((volatile uint32_t *)0xCC006800u)
#define __AIRegs ((volatile uint32_t *)0xCC006C00u)
#define InterruptPrioritizeTable ((uint32_t *)0x801852D8u)
#define __OSInterruptTable (*reinterpret_cast<OSInterruptHandler **>(0x802613A0u - 0x79A0u))
#define OS_PrevMask (*reinterpret_cast<volatile uint32_t *>(0x800000C4u))
#define OS_CurrMask (*reinterpret_cast<volatile uint32_t *>(0x800000C8u))
#define __OSLastInterrupt (*reinterpret_cast<int16_t *>(0x802613A0u - 0x7998u))
#define __OSLastInterruptSrr0 (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x799Cu))
#define __OSLastInterruptTime (*reinterpret_cast<OSTime *>(0x802613A0u - 0x7990u))

#define BIT(n) (0x80000000u >> (n))

void __OSInterruptInit(void) {
    __OSInterruptTable = (OSInterruptHandler *)0x80003040u;
    func_80082874(__OSInterruptTable, 0, 0x80);
    OS_PrevMask = 0;
    OS_CurrMask = 0;
    __PIRegs[1] = 0xF0;
    func_8008B428(0xFFFFFFE0u);
    func_80088E08(4, (void *)0x8008B87Cu);              // ExternalInterruptHandler
}

uint32_t SetInterruptMask(uint32_t mask, uint32_t current) {
    uint32_t reg;
    switch (__builtin_clz(mask)) {
    case 0: case 1: case 2: case 3: case 4:
        reg = 0;
        if (!(current & BIT(0))) reg |= 0x1;
        if (!(current & BIT(1))) reg |= 0x2;
        if (!(current & BIT(2))) reg |= 0x4;
        if (!(current & BIT(3))) reg |= 0x8;
        if (!(current & BIT(4))) reg |= 0x10;
        __MEMRegs[0x1C / 2] = (uint16_t)reg;
        mask &= 0x07FFFFFFu;
        break;
    case 5: case 6: case 7:
        reg = __DSPRegs[5];
        reg &= ~0x1F8u;
        if (!(current & BIT(5))) reg |= 0x10;
        if (!(current & BIT(6))) reg |= 0x40;
        if (!(current & BIT(7))) reg |= 0x100;
        __DSPRegs[5] = (uint16_t)reg;
        mask &= ~0x07000000u;
        break;
    case 8:
        reg = __AIRegs[0];
        reg &= ~0x2Cu;
        if (!(current & BIT(8))) reg |= 0x4;
        __AIRegs[0] = reg;
        mask &= ~BIT(8);
        break;
    case 9: case 10: case 11:
        reg = __EXIRegs[0];
        reg &= ~0x2C0Fu;
        if (!(current & BIT(9))) reg |= 0x1;
        if (!(current & BIT(10))) reg |= 0x4;
        if (!(current & BIT(11))) reg |= 0x400;
        __EXIRegs[0] = reg;
        mask &= ~0x00700000u;
        break;
    case 12: case 13: case 14:
        reg = __EXIRegs[5];
        reg &= ~0xC0Fu;
        if (!(current & BIT(12))) reg |= 0x1;
        if (!(current & BIT(13))) reg |= 0x4;
        if (!(current & BIT(14))) reg |= 0x400;
        __EXIRegs[5] = reg;
        mask &= ~0x000E0000u;
        break;
    case 15: case 16:
        reg = __EXIRegs[10];
        reg &= ~0xFu;
        if (!(current & BIT(15))) reg |= 0x1;
        if (!(current & BIT(16))) reg |= 0x4;
        __EXIRegs[10] = reg;
        mask &= ~0x00018000u;
        break;
    case 17: case 18: case 19: case 20: case 21: case 22: case 23: case 24: case 25: case 26:
        reg = 0xF0;
        if (!(current & BIT(17))) reg |= 0x800;
        if (!(current & BIT(20))) reg |= 0x8;
        if (!(current & BIT(21))) reg |= 0x4;
        if (!(current & BIT(22))) reg |= 0x2;
        if (!(current & BIT(23))) reg |= 0x1;
        if (!(current & BIT(24))) reg |= 0x100;
        if (!(current & BIT(25))) reg |= 0x1000;
        if (!(current & BIT(18))) reg |= 0x200;
        if (!(current & BIT(19))) reg |= 0x400;
        if (!(current & BIT(26))) reg |= 0x2000;
        __PIRegs[1] = reg;
        mask &= ~0x00007FE0u;
        break;
    default:
        break;
    }
    return mask;
}

uint32_t __OSMaskInterrupts(uint32_t global) {
    int enabled;
    uint32_t prev, local, mask;
    enabled = func_8008B060();
    prev = OS_PrevMask;
    local = OS_CurrMask;
    mask = global & ~(prev | local);
    global |= prev;
    OS_PrevMask = global;
    global |= local;
    while (mask) mask = func_8008B150(mask, global);
    func_8008B088(enabled);
    return prev;
}

uint32_t __OSUnmaskInterrupts(uint32_t global) {
    int enabled;
    uint32_t prev, local, mask;
    enabled = func_8008B060();
    prev = OS_PrevMask;
    local = OS_CurrMask;
    mask = global & (prev | local);
    global = prev & ~global;
    OS_PrevMask = global;
    global |= local;
    while (mask) mask = func_8008B150(mask, global);
    func_8008B088(enabled);
    return prev;
}

void __OSDispatchInterrupt(uint32_t exception, OSContextView *context) {
    uint32_t intsr, reg, cause, unmasked, mask;
    int16_t interrupt;
    OSInterruptHandler handler;
    uint32_t *prio;

    (void)exception;
    intsr = __PIRegs[0];
    intsr &= ~0x00010000u;
    if (intsr == 0 || (intsr & __PIRegs[1]) == 0) func_8008A480(context);
    cause = 0;
    if (intsr & 0x80) {
        reg = __MEMRegs[0x1E / 2];
        if (reg & 0x1) cause |= 0x80000000u;
        if (reg & 0x2) cause |= 0x40000000u;
        if (reg & 0x4) cause |= 0x20000000u;
        if (reg & 0x8) cause |= 0x10000000u;
        if (reg & 0x10) cause |= 0x08000000u;
    }
    if (intsr & 0x40) {
        reg = __DSPRegs[5];
        if (reg & 0x8) cause |= 0x04000000u;
        if (reg & 0x20) cause |= 0x02000000u;
        if (reg & 0x80) cause |= 0x01000000u;
    }
    if (intsr & 0x20) {
        reg = __AIRegs[0];
        if (reg & 0x8) cause |= 0x00800000u;
    }
    if (intsr & 0x10) {
        reg = __EXIRegs[0];
        if (reg & 0x2) cause |= 0x00400000u;
        if (reg & 0x8) cause |= 0x00200000u;
        if (reg & 0x800) cause |= 0x00100000u;
        reg = __EXIRegs[5];
        if (reg & 0x2) cause |= 0x00080000u;
        if (reg & 0x8) cause |= 0x00040000u;
        if (reg & 0x800) cause |= 0x00020000u;
        reg = __EXIRegs[10];
        if (reg & 0x2) cause |= 0x00010000u;
        if (reg & 0x8) cause |= 0x00008000u;
    }
    if (intsr & 0x2000) cause |= 0x20;
    if (intsr & 0x1000) cause |= 0x40;
    if (intsr & 0x400) cause |= 0x1000;
    if (intsr & 0x200) cause |= 0x2000;
    if (intsr & 0x100) cause |= 0x80;
    if (intsr & 0x8) cause |= 0x800;
    if (intsr & 0x4) cause |= 0x400;
    if (intsr & 0x2) cause |= 0x200;
    if (intsr & 0x800) cause |= 0x4000;
    if (intsr & 0x1) cause |= 0x100;
    unmasked = cause & ~(OS_PrevMask | OS_CurrMask);
    if (unmasked) {
        for (prio = InterruptPrioritizeTable;; ++prio) {
            mask = unmasked & *prio;
            if (mask) {
                interrupt = (int16_t)__builtin_clz(mask);
                break;
            }
        }
        handler = __OSInterruptTable[interrupt];
        if (handler) {
            if (interrupt > 4) {
                __OSLastInterrupt = interrupt;
                __OSLastInterruptTime = func_8008E848();
                __OSLastInterruptSrr0 = context->srr0;
            }
            func_8008D004();
            handler(interrupt, context);
            func_8008D044();
            func_8008D510();
            func_8008A480(context);
        }
    }
    func_8008A480(context);
}
}
