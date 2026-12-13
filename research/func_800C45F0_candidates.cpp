#include "types.h"

extern "C" s32 func_800C4D5C(s32 resource_id);
extern "C" void func_800CCB84(volatile u8 *renderer_resource, u32 enabled);
extern "C" void func_800CCC90(volatile u8 *renderer_resource,
                               const volatile u16 *image_state);
extern "C" void func_800CCA64(volatile u8 *renderer_resource, s32 mode);
extern "C" void func_800CCE48(volatile u8 *renderer_resource,
                               const volatile u32 *image_state);

// Resolve one renderer record and apply its packed image metadata with the
// caller-provided horizontal image offset.
extern "C" __attribute__((section(".text.func_800C45F0")))
s32 func_800C45F0(const volatile u8 *image_state, u32 horizontal_offset,
                  s32 resource_id) {
    const s32 handle = func_800C4D5C(resource_id);
    if (handle < 0 || image_state == 0)
        return -1;

    volatile u8 *const records = (volatile u8 *)0x80204E1Cu;
    volatile u8 *const renderer_resource =
        (volatile u8 *)*(volatile u32 *)(records + (u32)handle * 0x98 + 4);
    if (renderer_resource == 0)
        return -1;

    const u32 dx = horizontal_offset * 2;
    u16 state[28];
    state[0] = *(const volatile u16 *)(image_state + 0x1C);
    state[1] = *(const volatile u16 *)(image_state + 0x1E);
    state[2] = (u16)((*(const volatile u32 *)(image_state + 0x20) + dx) >> 16);
    state[3] = (u16)(*(const volatile u16 *)(image_state + 0x22) + dx);
    state[4] = (u16)((*(const volatile u32 *)(image_state + 0x24) + dx) >> 16);
    state[5] = (u16)(*(const volatile u16 *)(image_state + 0x26) + dx);
    state[6] = (u16)((*(const volatile u32 *)(image_state + 0x28) + dx) >> 16);
    state[7] = (u16)(*(const volatile u16 *)(image_state + 0x2A) + dx);
    for (u32 i = 8; i < 28; ++i)
        state[i] = *(const volatile u16 *)(image_state + 0x1C + i * 2);

    func_800CCB84(renderer_resource, 0);
    func_800CCC90(renderer_resource, state);
    func_800CCA64(renderer_resource, 0);
    func_800CCE48(renderer_resource, (const volatile u32 *)(state + 8));
    return handle;
}
