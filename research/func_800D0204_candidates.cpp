#include "types.h"

extern "C" float func_800D04FC(s32);
extern "C" void func_800D05F8(volatile u8 *);
extern "C" void func_800D06B0(volatile u8 *);
extern "C" void func_800D0654(volatile u8 *);
extern "C" void func_800D0774(volatile u8 *);
extern "C" void func_800D08F8(volatile u8 *, volatile u8 *);
extern "C" void func_800CCA64(volatile u8 *, u32);
extern "C" void func_800CCEEC(volatile u8 *, float);
extern "C" void func_800CCC34(volatile u8 *, u32, u32);
extern "C" void func_800CEB08(volatile u8 *, s32);
extern "C" void func_800CEB30(volatile u8 *, s32);
extern "C" void func_800CEB58(volatile u8 *, s32);
extern "C" void func_800CEB8C(volatile u8 *, u32);
extern "C" void func_800CEBF8(volatile u8 *, u32);

static s32 scaled_signed_word(u32 bits, float scale) {
    volatile float value = (float)(s32)bits;
    volatile float result = value * scale;
    return (s32)result;
}

// Process the linked animation-channel list, update its render state, and queue it.
extern "C" __attribute__((section(".text.func_800D0204")))
void func_800D0204(volatile u8 *context) {
    volatile u8 *object = *(volatile u8 **)(context + 8);
    volatile float normalization = *(volatile float *)(context + 0x0C) /
        *(volatile float *)0x8025ADB8;
    u32 sum_a = 0, sum_b = 0, sum_c = 0, sum_d = 0;
    u32 color_mode = 1, color_a = 0x7F, color_b = 0x40;
    u32 material_a = 0, material_b = 0;

    for (volatile u8 *node = *(volatile u8 **)(context + 0x10); node;
         node = *(volatile u8 **)node) {
        const u32 kind = *(volatile u32 *)(node + 4);
        switch (kind) {
        case 1:
            func_800D0774(node);
            normalization = normalization + *(volatile float *)(node + 0x24);
            color_b = *(volatile u8 *)(node + 0x1C);
            color_a = *(volatile u8 *)(node + 0x1D);
            sum_b += *(volatile u32 *)(node + 0x28);
            material_a = *(volatile u16 *)(node + 0x20);
            material_b = *(volatile u16 *)(node + 0x22);
            color_mode = *(volatile u8 *)(node + 0x1E);
            break;
        case 2:
            color_b = *(volatile u8 *)(node + 8);
            color_a = *(volatile u8 *)(node + 9);
            break;
        case 3:
            material_a = *(volatile u16 *)(node + 8);
            material_b = *(volatile u16 *)(node + 0x0A);
            break;
        case 4:
            color_mode = *(volatile u8 *)(node + 8);
            break;
        case 5:
            sum_a += *(volatile u32 *)(node + 8);
            break;
        case 6:
            func_800D05F8(node);
            sum_a += *(volatile u32 *)(node + 0x10);
            break;
        case 7:
            func_800D06B0(node + 8);
            sum_a += (u32)scaled_signed_word(*(volatile u32 *)(node + 0x28),
                                              *(volatile float *)(node + 0x24));
            break;
        case 8:
            sum_b += *(volatile u32 *)(node + 8);
            break;
        case 9:
            sum_c += *(volatile u32 *)(node + 8);
            break;
        case 10:
            sum_d += *(volatile u32 *)(node + 8);
            break;
        case 11:
            func_800D0654(node);
            sum_b += *(volatile u32 *)(node + 0x10);
            break;
        case 12:
            func_800D0654(node);
            sum_c += *(volatile u32 *)(node + 0x10);
            break;
        case 13:
            func_800D0654(node);
            sum_d += *(volatile u32 *)(node + 0x10);
            break;
        case 14:
            func_800D06B0(node + 8);
            sum_b += (u32)scaled_signed_word(*(volatile u32 *)(node + 0x28),
                                              *(volatile float *)(node + 0x24));
            break;
        case 15:
            func_800D06B0(node + 8);
            sum_c += (u32)scaled_signed_word(*(volatile u32 *)(node + 0x28),
                                              *(volatile float *)(node + 0x24));
            break;
        case 16:
            func_800D06B0(node + 8);
            sum_d += (u32)scaled_signed_word(*(volatile u32 *)(node + 0x28),
                                              *(volatile float *)(node + 0x24));
            break;
        case 17:
            func_800D08F8(node, object);
            break;
        default:
            break;
        }
    }

    normalization = normalization * func_800D04FC((s32)sum_a >> 16);
    func_800CCA64(object, color_mode & 0xFF);
    func_800CCEEC(object, normalization);
    func_800CCC34(object, material_a, material_b);
    func_800CEB08(object, (s32)sum_b >> 16);
    func_800CEB30(object, (s32)sum_c >> 16);
    func_800CEB58(object, (s32)sum_d >> 16);
    func_800CEB8C(object, color_b & 0xFF);
    func_800CEBF8(object, color_a & 0xFF);

}
