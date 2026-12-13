// The game's linear allocator (0x8000F31C..0x8000F4C8): one 0x12E5800-byte arena (base 0x800FCC98) filled from the
// bottom (APP_Malloc, offset 0x800FCCA4) and from the top (APP_TempMalloc, offset 0x800FCCA8), plus a second bump
// region at 0x80194C00 (offset 0x800FCC9C) bounded by the same top; the arena setup / reset and a 32-byte rounding
// wrapper.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define ARENA_BASE 0x800FCC98u
#define ALT_USED 0x800FCC9Cu
#define LOW_USED 0x800FCCA4u
#define HIGH_MARK 0x800FCCA8u
#define ARENA_SIZE 0x12E5800u

extern "C" {
void func_800B84D8(void);
void func_800B84F8(void);
void func_800BA52C(int a, int b);
uint32_t func_800897C8(uint32_t heap, uint32_t size);
void *func_80082874(void *p, int c, uint32_t n);                // memset

uint32_t func_8000F31C(uint32_t size, uint32_t align, int alt) {
    uint32_t mask = align - 1;
    if (alt != 0) {
        uint32_t off = W(ALT_USED);
        if (off & mask)
            off = (off | mask) + 1;
        uint32_t end = off + size;
        if (end > W(HIGH_MARK))
            return 0;
        W(ALT_USED) = end;
        return 0x80194C00u + off;
    }
    uint32_t off = W(LOW_USED);
    if (off & mask)
        off = (off | mask) + 1;
    uint32_t end = off + size;
    if (end > W(HIGH_MARK))
        return 0;
    W(LOW_USED) = end;
    return W(ARENA_BASE) + off;
}

uint32_t func_8000F3B8(uint32_t size, uint32_t align) {
    return func_8000F31C(size, align, 0);
}

void func_8000F3DC(void) {
    func_800B84D8();
    W(LOW_USED) = 0;
    func_800B84F8();
    func_800BA52C(0x34, 0x64);
}

void func_8000F418(void) {
    uint32_t base = func_800897C8(W(0x802594E0u), ARENA_SIZE);
    W(ARENA_BASE) = base;
    func_80082874((void *)base, 0, ARENA_SIZE);
}

uint32_t func_8000F468(uint32_t size, uint32_t align) {
    uint32_t mask = align - 1, off = W(HIGH_MARK) - size;
    if (off & mask)
        off = (off | mask) - mask;
    if (off < W(LOW_USED))
        return 0;
    W(HIGH_MARK) = off;
    return W(ARENA_BASE) + off;
}

void func_8000F4B4(void) {
    W(HIGH_MARK) = ARENA_SIZE;
}

uint32_t func_8000F4C8(uint32_t align, uint32_t size) {
    if (size & 0x1F)
        size = size + 0x20 - (size & 0x1F);
    return func_8000F3B8(size, align);
}
}
