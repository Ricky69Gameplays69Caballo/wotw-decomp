#include "types.h"

extern "C" s32 func_800C4D5C(s32 resource_id);
extern "C" void func_800CCB84(void *renderer_resource, s32 enabled);
extern "C" void func_800CCC90(void *renderer_resource, const u16 *image_state);
extern "C" void func_800CCA64(void *renderer_resource, s32 mode);
extern "C" void func_800CCE48(void *renderer_resource, const u16 *image_state);

extern "C" __attribute__((section(".text.func_800C4790")))
s32 func_800C4790(const volatile u8 *image, s32 resource_id,
                  u32 horizontal_offset, u32 vertical_offset) {
    const s32 handle = func_800C4D5C(resource_id);
    if (handle < 0 || image == 0) return -1;

    volatile u8 *const records = (volatile u8 *)0x80204E1Cu;
    void *const renderer_resource = *(void **)(records + (u32)handle * 0x98 + 4);
    if (renderer_resource == 0) return -1;

    const u32 dx = horizontal_offset * 2;
    const u32 dy = vertical_offset * 2;
    u16 state[28];
    state[0] = 1;
    state[1] = *(const volatile u16 *)(image + 0x1E);
    state[2] = (u16)((*(const volatile u32 *)(image + 0x20) + dx) >> 16);
    state[3] = (u16)(*(const volatile u16 *)(image + 0x22) + dx);
    state[4] = (u16)(dy >> 16);
    state[5] = (u16)dy;
    state[6] = (u16)((*(const volatile u32 *)(image + 0x28) + dx) >> 16);
    state[7] = (u16)(*(const volatile u16 *)(image + 0x2A) + dx);
    state[8] = *(const volatile u16 *)(image + 0x2C);
    state[9] = *(const volatile u16 *)(image + 0x2E);
    state[10] = *(const volatile u16 *)(image + 0x30);
    state[11] = *(const volatile u16 *)(image + 0x32);
    state[12] = *(const volatile u16 *)(image + 0x34);
    state[13] = *(const volatile u16 *)(image + 0x36);
    state[14] = *(const volatile u16 *)(image + 0x38);
    state[15] = *(const volatile u16 *)(image + 0x3A);
    state[16] = *(const volatile u16 *)(image + 0x3C);
    state[17] = *(const volatile u16 *)(image + 0x3E);
    state[18] = *(const volatile u16 *)(image + 0x40);
    state[19] = *(const volatile u16 *)(image + 0x42);
    state[20] = *(const volatile u16 *)(image + 0x44);
    state[21] = *(const volatile u16 *)(image + 0x46);
    state[22] = *(const volatile u16 *)(image + 0x48);
    state[23] = *(const volatile u16 *)(image + 0x4A);
    state[24] = *(const volatile u16 *)(image + 0x4C);
    state[25] = *(const volatile u16 *)(image + 0x4E);
    state[26] = *(const volatile u16 *)(image + 0x50);
    state[27] = *(const volatile u16 *)(image + 0x52);

    func_800CCB84(renderer_resource, 1);
    func_800CCC90(renderer_resource, state);
    func_800CCA64(renderer_resource, 0);
    func_800CCE48(renderer_resource, state + 8);
    return handle;
}
