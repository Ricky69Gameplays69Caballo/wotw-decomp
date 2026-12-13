#include "types.h"

extern "C" u32 __cvt_fp2unsigned(double value);

// Advance a table-driven renderer animation channel and interpolate its
// current and next samples using the channel's normalized timer.
extern "C" __attribute__((section(".text.func_800D06B0")))
void func_800D06B0(volatile u8 *channel) {
    const float step = *(volatile float *)(channel + 0x08);
    const float old_timer = *(volatile float *)(channel + 0x10);
    float timer = old_timer + step;
    *(volatile float *)(channel + 0x10) = timer;

    if (timer >= *(volatile float *)0x8025ADD0u) {
        timer = timer - timer;
        *(volatile float *)(channel + 0x10) = timer;

        const u32 advance = __cvt_fp2unsigned((double)(old_timer + step));
        const u32 count = *(volatile u32 *)(channel + 0x04);
        const u32 old_index = *(volatile u32 *)(channel + 0x0C);
        const u32 index = (old_index + advance) % count;
        *(volatile u32 *)(channel + 0x0C) = index;

        const float previous = *(volatile float *)(channel + 0x18);
        *(volatile float *)(channel + 0x14) = previous;
        const u32 table = *(volatile u32 *)(channel + 0x00);
        *(volatile float *)(channel + 0x18) =
            *(volatile float *)((volatile u8 *)table + index * 4);
    }

    const float current = *(volatile float *)(channel + 0x14);
    const float next = *(volatile float *)(channel + 0x18);
    const float remaining = current - next;
    const float weighted = timer * remaining;
    *(volatile float *)(channel + 0x1C) = current - weighted;
}
