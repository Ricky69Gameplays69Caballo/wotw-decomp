#include "types.h"

extern "C" void func_800C03A8(const char *format, ...);
extern "C" void func_800C44A8(volatile u8 *renderer_record);
extern "C" void func_800C51CC(void *voice_record, u32 preserve_history);
extern "C" void func_800C5480(volatile u8 *resource_record);

// Release the renderer record(s) owned by one resource-registry slot.
extern "C" __attribute__((section(".text.func_800C4E58")))
s32 func_800C4E58(s32 registry_index) {
    volatile u8 *const registry = (volatile u8 *)0x8020741Cu;
    volatile u32 *const renderer_state = (volatile u32 *)0x80208D1Cu;
    volatile u8 *const renderer_records = (volatile u8 *)0x80204E1Cu;
    volatile u8 *const slot = registry + (u32)registry_index * 0x64;

    const u32 was_busy = *(volatile u32 *)(slot + 0x58);
    if (was_busy != 0)
        return -1;
    *(volatile u32 *)(slot + 0x58) = 1;

    const s32 primary_handle = *(volatile s32 *)slot;
    volatile u8 *const primary = renderer_records + (u32)primary_handle * 0x98;
    if (*(volatile u32 *)(primary + 0x94) == 0) {
        func_800C03A8((const char *)0x800F9880u, registry_index);
        return -1;
    }

    if (renderer_state[primary_handle] > 1)
        func_800C44A8(primary);
    renderer_state[primary_handle] = was_busy;
    func_800C51CC(const_cast<u8 *>(primary), 0);

    *(volatile u32 *)(primary + 0x94) = was_busy;
    const s32 secondary_handle = *(volatile s32 *)(slot + 4);
    if (secondary_handle >= 0) {
        volatile u8 *const secondary = renderer_records + (u32)secondary_handle * 0x98;
        if (renderer_state[secondary_handle] > 1)
            func_800C44A8(secondary);
        renderer_state[secondary_handle] = was_busy;
        func_800C51CC(const_cast<u8 *>(secondary), 0);
        *(volatile u32 *)(secondary + 0x94) = was_busy;
    }

    func_800C5480(slot);
    *(volatile u32 *)(slot + 0x5C) = 0;
    return primary_handle;
}
