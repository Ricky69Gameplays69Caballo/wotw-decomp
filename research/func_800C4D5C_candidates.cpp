#include "types.h"

extern "C" s32 func_800C4FBC(s32 *renderer_handle);
extern "C" void func_800C0460(const char *format, ...);
extern "C" void func_800C03A8(const char *format, ...);

extern "C" __attribute__((section(".text.func_800C4D5C")))
s32 func_800C4D5C(s32 resource_id) {
    volatile u8 *const records = (volatile u8 *)0x80204E1Cu;
    u32 index = 0;
    for (; index < 64; ++index) {
        volatile u8 *const record = records + index * 0x98;
        if (*(volatile s32 *)(record + 0x88) == 0) {
            *(volatile s32 *)(record + 0x88) = 1;
            *(volatile s32 *)(record + 0x94) = 1;
            func_800C0460((const char *)0x800F9848, index);
            return (s32)index;
        }
    }

    s32 renderer_handle = -1;
    const s32 registry_index = func_800C4FBC(&renderer_handle);
    if (registry_index < 0 || renderer_handle < 0) return -1;

    volatile u8 *const record = records + (u32)renderer_handle * 0x98;
    *(volatile s32 *)(record + 0x88) = 1;
    *(volatile s32 *)(record + 0x94) = 1;
    func_800C03A8((const char *)0x800F9864, renderer_handle);
    if (*(volatile u32 *)(record + 4) == 0) return -1;
    return renderer_handle;
}
