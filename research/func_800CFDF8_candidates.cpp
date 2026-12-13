#include "types.h"

extern "C" float func_800D04FC(s32);
extern "C" void func_800D0654(volatile u8 *);
extern "C" void func_800D0774(volatile u8 *);
extern "C" void func_800D08F8(volatile u8 *, volatile u8 *);
extern "C" void func_800CCBD0(volatile u8 *);
extern "C" void func_800CCA64(volatile u8 *, u32);
extern "C" void func_800CCEEC(volatile u8 *, float);
extern "C" void func_800CCC34(volatile u8 *, u32, u32);
extern "C" void func_800CDC6C(volatile u8 *, u32, s32, s32, s32, u32, u32, u32);
extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32);

static s32 scaled_signed_word(u32 bits, float scale) {
    volatile float value = (float)(s32)bits;
    volatile float result = value * scale;
    return (s32)result;
}

// Update a renderer from its linked channel list, then enqueue this context.
extern "C" __attribute__((section(".text.func_800CFDF8")))
void func_800CFDF8(volatile u8 *context) {
    volatile u8 *object = *(volatile u8 **)(context + 8);
    func_800CCBD0(object);

    volatile float normalization = *(volatile float *)(context + 0x0C) /
        *(volatile float *)0x8025ADA0;
    u32 sum_a = 0, sum_b = 0, sum_c = 0, sum_d = 0;
    u32 color_mode = 1, color_a = 0x7F, color_b = 0x40;
    u32 material_a = 0, material_b = 0;

    for (volatile u8 *node = *(volatile u8 **)(context + 0x10); node;
         node = *(volatile u8 **)node) {
        switch (*(volatile u32 *)(node + 4)) {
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
            sum_a += *(volatile u32 *)(node + 0x10);
            break;
        case 7:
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
            sum_b += *(volatile u32 *)(node + 0x10);
            break;
        case 12:
            sum_c += *(volatile u32 *)(node + 0x10);
            break;
        case 13:
            sum_d += *(volatile u32 *)(node + 0x10);
            break;
        case 14:
            sum_b += (u32)scaled_signed_word(*(volatile u32 *)(node + 0x28),
                                              *(volatile float *)(node + 0x24));
            break;
        case 15:
            sum_c += (u32)scaled_signed_word(*(volatile u32 *)(node + 0x28),
                                              *(volatile float *)(node + 0x24));
            break;
        case 16:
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
    func_800CDC6C(object, 0, (s32)sum_b >> 16, (s32)sum_c >> 16,
                  (s32)sum_d >> 16, color_b & 0xFF, color_a & 0xFF, 0);

    const u32 interrupt_state = OSDisableInterrupts();
    volatile u32 *head = (volatile u32 *)0x80259EA8;
    const u32 previous = *head;
    if (previous) {
        *(volatile u32 *)(previous + 4) = (u32)context;
        *(volatile u32 *)context = previous;
    } else {
        *(volatile u32 *)context = 0;
    }
    *(volatile u32 *)(context + 4) = 0;
    *head = (u32)context;
    OSRestoreInterrupts(interrupt_state);
}
