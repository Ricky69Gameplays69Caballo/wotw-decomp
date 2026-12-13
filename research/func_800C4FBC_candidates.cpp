#include "types.h"

extern "C" s32 func_800C4E58(s32 index);
extern "C" s32 func_800C4CF0(s32 index);
extern "C" void func_800C6C00(volatile u32 *entry);

// Select the highest-priority eligible renderer resource slot, unlink its old
// resource associations, and optionally return the released handle.
extern "C" __attribute__((section(".text.func_800C4FBC")))
s32 func_800C4FBC(s32 *released_handle) {
    volatile u8 *const registry = (volatile u8 *)0x8020741Cu;
    volatile u8 *const renderer_table = (volatile u8 *)0x8020921Cu;
    u32 highest_priority = 1;
    s32 selected = -1;

    for (u32 index = 0; index < 64; ++index) {
        volatile u8 *const slot = registry + index * 0x64;
        const u32 priority = *(volatile u32 *)(slot + 0x3C);
        if (*(volatile u32 *)(slot + 0x5C) != 0 &&
            priority > highest_priority &&
            *(volatile u32 *)(slot + 0x54) == 0 &&
            *(volatile u32 *)(slot + 0x60) == 0) {
            highest_priority = priority;
            selected = (s32)index;
        }
    }
    if (selected < 0)
        return -1;

    const u32 resource_slot = 0x8020741Cu + (u32)selected * 0x64;
    const bool identity_match =
        *(volatile u32 *)(renderer_table + 4) != 0 &&
        *(volatile u32 *)renderer_table == resource_slot;
    if (identity_match)
        *(volatile u32 *)(renderer_table + 0x80) = 0;
    const s32 old_handle = func_800C4E58(selected);
    func_800C4CF0(selected);
    if (identity_match)
        func_800C6C00((volatile u32 *)renderer_table);
    if (released_handle != 0)
        *released_handle = old_handle;
    return selected;
}
