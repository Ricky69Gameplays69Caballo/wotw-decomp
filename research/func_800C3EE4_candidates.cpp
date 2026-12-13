#include "types.h"

extern "C" s32 func_800C4C84(s32 value);
extern "C" void func_800C454C(volatile u8 *renderer_record);
extern "C" void func_800C03A8(const char *format, ...);

// Release a resource-key slot and the renderer records associated with both
// its primary and optional secondary handle.
extern "C" __attribute__((section(".text.func_800C3EE4")))
void func_800C3EE4(s32 resource_key) {
    if (*(volatile s32 *)0x80259730 == 0)
        return;
    func_800C03A8("renderer resource release");

    const s32 slot_index = func_800C4C84(resource_key);
    if (slot_index < 0)
        return;

    volatile u8 *const registry = (volatile u8 *)0x8020741Cu;
    volatile u8 *const table = (volatile u8 *)0x8020921Cu;
    volatile u8 *const slot = registry + (u32)slot_index * 0x64;
    if (*(volatile s32 *)(slot + 0x40) == 2)
        return;

    const s32 handle = *(volatile s32 *)slot;
    const s32 secondary = *(volatile s32 *)(slot + 4);
    const bool table_identity = *(volatile u32 *)table == (u32)slot;
    if (table_identity)
        *(volatile s32 *)(slot + 0x40) = 2;

    volatile s32 *const states = (volatile s32 *)0x80208D1Cu;
    if (states[handle] == 3)
        return;

    if (table_identity) {
        volatile u8 *const entry = table;
        if (*(volatile s32 *)(entry + 0x48) != 0)
            *(volatile s32 *)(entry + 0x88) = 1;
    }

    if (states[handle] == 2) {
        func_800C454C((volatile u8 *)0x80204E1Cu + (u32)handle * 0x98);
        states[handle] = 3;
    }
    if (secondary >= 0 && states[secondary] == 2) {
        func_800C454C((volatile u8 *)0x80204E1Cu + (u32)secondary * 0x98);
        states[secondary] = 3;
    }
    *(volatile s32 *)(slot + 0x40) = 2;
}
