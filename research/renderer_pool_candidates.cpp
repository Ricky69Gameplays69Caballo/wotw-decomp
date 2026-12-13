#include <stdint.h>

extern "C" void func_800B9E08(uint32_t message_index);
extern "C" void func_800B2468(void);
extern "C" void *func_800B9E80(uint32_t bytes, uint32_t alignment, uint32_t flags);
extern "C" void *func_80082874(void *buffer, uint32_t value, uint32_t size);

static volatile uint32_t *const g_pool_cursor =
    reinterpret_cast<volatile uint32_t *>(0x80188630u);
static volatile uint32_t *const g_pool_storage =
    reinterpret_cast<volatile uint32_t *>(0x80188634u);
static volatile uint32_t *const g_pool_capacity =
    reinterpret_cast<volatile uint32_t *>(0x801888C4u);

// Resets and allocates the scene renderer's fixed-slot pool.
extern "C" void func_800AEBD4(void) {
    *g_pool_cursor = 0;
    *g_pool_storage = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(
        func_800B9E80(*g_pool_capacity << 6, 0x10, 0)));
    func_800B2468();
}


static volatile uint32_t *const g_render_scratch_size =
    reinterpret_cast<volatile uint32_t *>(0x801888F0u);
static volatile uint32_t *const g_render_scratch =
    reinterpret_cast<volatile uint32_t *>(0x80188650u);
static volatile uint32_t *const g_render_scratch_state_a =
    reinterpret_cast<volatile uint32_t *>(0x80188654u);
static volatile uint32_t *const g_render_scratch_state_b =
    reinterpret_cast<volatile uint32_t *>(0x80188658u);

// Allocates and clears the render scratch buffer, then resets its state flags.
extern "C" void func_800B1950(void) {
    uint32_t size = *g_render_scratch_size;
    void *buffer = func_800B9E80(size, 0x20, 0);
    *g_render_scratch = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(buffer));
    func_80082874(buffer, 0, size);
    *g_render_scratch_state_a = 0;
    *g_render_scratch_state_b = 0;
}

// Allocates count fixed 64-byte slots from the scene renderer pool.
extern "C" void *func_800AEC50(uint32_t count) {
    uint32_t cursor = *g_pool_cursor;
    uint32_t next = cursor + count;
    if (next >= *g_pool_capacity) {
        func_800B9E08(16);
        return 0;
    }
    *g_pool_cursor = next;
    return reinterpret_cast<void *>(*g_pool_storage + (cursor << 6));
}
