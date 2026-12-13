#include "types.h"

extern "C" u32 __cvt_fp2unsigned(double value);
extern "C" u32 func_800CDC64(void);

// Resolve normalized animation parameters through the original channel table.
extern "C" __attribute__((section(".text.func_800D0774")))
void func_800D0774(volatile u8 *channel) {
    if (*(volatile u32 *)(channel + 0x18) == 0)
        return;

    const float angle0 = *(volatile float *)(channel + 0x08);
    const float zero = *(volatile float *)0x8025ADD8;
    const float tau = *(volatile float *)0x8025ADE0;
    const float degrees = *(volatile float *)0x8025ADDC;
    u32 index0;
    if (angle0 > zero) {
        volatile float ratio = angle0 / tau;
        volatile float scaled = degrees * ratio;
        index0 = __cvt_fp2unsigned((double)scaled);
    } else if (angle0 < zero) {
        volatile float ratio = angle0 / tau;
        volatile float scaled = degrees * ratio;
        volatile float shifted = degrees + scaled;
        index0 = __cvt_fp2unsigned((double)shifted);
    } else {
        index0 = 0;
    }

    const float angle1 = *(volatile float *)(channel + 0x0C);
    u32 index1;
    if (angle1 > zero) {
        volatile float ratio = angle1 / tau;
        volatile float scaled = degrees * ratio;
        index1 = __cvt_fp2unsigned((double)scaled);
    } else if (angle1 < zero) {
        volatile float ratio = angle1 / tau;
        volatile float scaled = degrees * ratio;
        volatile float shifted = degrees + scaled;
        index1 = __cvt_fp2unsigned((double)shifted);
    } else {
        index1 = 0;
    }

    *(volatile u32 *)(channel + 0x18) = 0;
    const u32 mode = func_800CDC64();
    const volatile u8 *table = (const volatile u8 *)0x8018FA10;
    *(volatile u8 *)(channel + 0x1C) = mode == 3 ? table[index0 + 0x2D0] : table[index0];
    *(volatile u8 *)(channel + 0x1D) = table[index0 + 0x168];
    *(volatile u16 *)(channel + 0x20) = table[index0 + 0x438];
    *(volatile u16 *)(channel + 0x22) = table[index0 + 0x5A0];
    *(volatile u8 *)(channel + 0x1E) = table[index1 + 0x708];

    volatile float x_scale = *(volatile float *)(channel + 0x14) / *(volatile float *)0x80259EB0;
    *(volatile float *)(channel + 0x24) = x_scale;
    volatile float y_scale = *(volatile float *)(channel + 0x10) / *(volatile float *)0x80259EB4;
    volatile float scaled_y = *(volatile float *)0x8025ADE4 * y_scale;
    *(volatile s32 *)(channel + 0x28) = (s32)scaled_y;
}
