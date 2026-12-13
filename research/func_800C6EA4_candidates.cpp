#include "types.h"

extern "C" {
void OSInit(void);
void VIInit(void);
void PADInit(void);
void DVDInit(void);
u32 OSGetArenaLo(void);
u32 OSGetArenaHi(void);
u32 OSInitAlloc(u32 arena_lo, u32 arena_hi, u32 heap_count);
void OSSetArenaLo(u32 arena_lo);
s32 OSCreateHeap(u32 heap_start, u32 heap_end);
void OSSetCurrentHeap(s32 heap);

void func_800C6EA4(void) {
    volatile u32 *initialized = (volatile u32 *)0x80189DE8;
    if (*initialized != 0) {
        return;
    }

    OSInit();
    VIInit();
    PADInit();
    DVDInit();

    u32 arena_lo = OSGetArenaLo();
    u32 arena_hi = OSGetArenaHi();
    u32 allocator_lo = OSInitAlloc(arena_lo, arena_hi, 1);
    OSSetArenaLo(allocator_lo);

    u32 aligned_hi = arena_hi & ~0x1Fu;
    s32 heap = OSCreateHeap((allocator_lo + 0x1Fu) & ~0x1Fu, aligned_hi);
    OSSetCurrentHeap(heap);
    OSSetArenaLo(aligned_hi);
    *initialized = 1;
}
}
