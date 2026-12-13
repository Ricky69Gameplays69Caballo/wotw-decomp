typedef unsigned int u32;

extern "C" void *APP_Malloc__FUiUiUi(u32 size, u32 heap, u32 alignment);
// r5 selects the upper allocator when nonzero; the low allocator is used by the wrapper.
extern "C" void *APP_Malloc__FUiUi(u32 size, u32 alignment, u32 use_upper_region);
extern "C" void *func_800897C8(u32 heap, u32 size);
extern "C" void *memset(void *destination, int value, u32 size);

// The temporary arena stores its bounds and cursor in these original globals.
static volatile u32 *const s_temp_heap_lower = (volatile u32 *)0x800FCCA4;
static volatile u32 *const s_temp_heap_base = (volatile u32 *)0x800FCC98;
static volatile u32 *const s_temp_heap_cursor = (volatile u32 *)0x800FCCA8;
static volatile u32 *const s_main_heap_lower_cursor = (volatile u32 *)0x800FCCA4;
static volatile u32 *const s_main_heap_upper_cursor = (volatile u32 *)0x800FCC9C;
static volatile u32 *const s_main_heap_limit = (volatile u32 *)0x800FCCA8;
static volatile u32 *const s_main_heap_base = (volatile u32 *)0x800FCC98;

// 0x8000F31C: aligned allocation from either end of the main game heap.
extern "C" void *APP_Malloc__FUiUi(u32 size, u32 alignment, u32 use_upper_region) {
    u32 mask = alignment - 1;
    if (use_upper_region != 0) {
        u32 cursor = *s_main_heap_upper_cursor;
        if ((cursor & mask) != 0)
            cursor = (cursor | mask) + 1;
        u32 end = cursor + size;
        if (end > *s_main_heap_limit)
            return 0;
        *s_main_heap_upper_cursor = end;
        return (void *)(0x80194c00 + cursor);
    }
    u32 cursor = *s_main_heap_lower_cursor;
    if ((cursor & mask) != 0)
        cursor = (cursor | mask) + 1;
    u32 end = cursor + size;
    if (end > *s_main_heap_limit)
        return 0;
    *s_main_heap_lower_cursor = end;
    return (void *)(*s_main_heap_base + cursor);
}

// 0x8000F418: reserve and clear the game's fixed-size temporary heap arena.
extern "C" void func_8000F418(void) {
    const u32 arena_size = 0x012e5800;
    void *arena = func_800897C8(*(volatile u32 *)0x802594E0, arena_size);
    *(volatile u32 *)0x800FCC98 = (u32)arena;
    memset(arena, 0, arena_size);
}

// 0x8000F468: allocate downward from the temporary arena with power-of-two alignment.
extern "C" void *APP_TempMalloc__FUiUi(u32 size, u32 alignment) {
    u32 mask = alignment - 1;
    u32 candidate = *s_temp_heap_cursor - size;
    if ((candidate & mask) != 0)
        candidate = (candidate | mask) - mask;
    if (candidate < *s_temp_heap_lower)
        return 0;
    *s_temp_heap_cursor = candidate;
    return (void *)(*s_temp_heap_base + candidate);
}

// 0x8000F4C8: route temporary allocations through APP_Malloc at 32-byte size granularity.
extern "C" void *func_8000F4C8(u32 heap, u32 size, u32 alignment) {
    u32 remainder = size & 0x1f;
    if (remainder != 0)
        size = (size + 0x20) - remainder;
    return APP_Malloc__FUiUiUi(size, heap, alignment);
}
