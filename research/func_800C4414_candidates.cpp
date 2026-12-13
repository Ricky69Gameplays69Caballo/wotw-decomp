#include "types.h"

extern "C" void func_800CFDF8(volatile u8 *object);

// Register a renderer object in the global display list after constructing
// its embedded renderable object.
extern "C" __attribute__((section(".text.func_800C4414")))
void func_800C4414(volatile u8 *renderer_record) {
    if (renderer_record == 0)
        return;

    func_800CFDF8(renderer_record + 8);

    volatile u32 *const count = (volatile u32 *)0x80259790u;
    volatile u32 *const current_state = (volatile u32 *)0x80259750u;
    volatile u32 *const display_list = (volatile u32 *)0x8020901Cu;
    const u32 index = *count;

    display_list[index] = (u32)renderer_record;
    *(volatile u32 *)(renderer_record + 0x90) = *current_state;
    *count = index + 1;
}
