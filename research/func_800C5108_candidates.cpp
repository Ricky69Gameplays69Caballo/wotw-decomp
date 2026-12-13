#include "types.h"

extern "C" s32 func_800C4E58(s32 registry_index);
extern "C" s32 func_800C4CF0(s32 registry_index);
extern "C" void func_800C6C00(volatile u32 *entry);

// Reclaim the first idle renderer-table resource whose backing buffer is live.
extern "C" __attribute__((section(".text.func_800C5108")))
s32 func_800C5108(void) {
    volatile u8 *const table = (volatile u8 *)0x8020921Cu;
    volatile u8 *const renderer_records = (volatile u8 *)0x80204E1Cu;
    volatile u8 *const resource = *(volatile u8 **)table;
    const u32 priority = *(volatile u32 *)(resource + 0x3C);

    if (priority <= 1 || *(volatile u32 *)(table + 0x98) != 0 ||
        *(volatile u32 *)(table + 0x84) == 0)
        return -1;

    const u32 renderer_handle = *(volatile u32 *)resource;
    volatile u8 *const renderer = renderer_records + renderer_handle * 0x98;
    const s32 registry_index = *(volatile s32 *)renderer;
    func_800C4E58(registry_index);
    func_800C4CF0(registry_index);
    func_800C6C00((volatile u32 *)table);
    return 0;
}
