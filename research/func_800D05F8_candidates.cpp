#include "types.h"

// Advance one signed integer animation channel, clamping at its upper bound
// for positive steps and at its lower bound for non-positive steps.
extern "C" __attribute__((section(".text.func_800D05F8")))
void func_800D05F8(volatile u8 *channel) {
    const s32 bound = *(volatile s32 *)(channel + 0x0C);
    const s32 old_value = *(volatile s32 *)(channel + 0x10);
    if (old_value == bound)
        return;

    const s32 step = *(volatile s32 *)(channel + 0x08);
    const u32 next_bits = (u32)old_value + (u32)step;
    s32 next_value = (s32)next_bits;
    *(volatile u32 *)(channel + 0x10) = next_bits;

    if (step > 0) {
        if (next_value > bound)
            *(volatile s32 *)(channel + 0x10) = bound;
    } else if (step < 0 && next_value < bound) {
        *(volatile s32 *)(channel + 0x10) = bound;
    }
}
