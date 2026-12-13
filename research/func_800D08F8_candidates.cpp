#include "types.h"

// Complete a configured animation channel and publish its selected range.
extern "C" __attribute__((section(".text.func_800D08F8")))
void func_800D08F8(volatile u8 *channel, volatile u8 *state) {
    if (*(volatile u32 *)(channel + 0x10) == 0)
        return;

    if (*(volatile u32 *)(channel + 0x08) != 0) {
        *(volatile u32 *)(channel + 0x08) = 0;
        *(volatile u16 *)(state + 0x1F2) = 1;
        *(volatile u16 *)(state + 0x1F4) = 0;
        *(volatile u32 *)(state + 0x1C) |= 0x00200000;
    } else {
        *(volatile u32 *)(state + 0x1C) |= 0x00400000;
    }

    const u32 index = *(volatile u32 *)(channel + 0x0C);
    const volatile u16 *ranges = (const volatile u16 *)0x80190288;
    *(volatile u16 *)(state + 0x1F6) = ranges[index * 2];
    *(volatile u16 *)(state + 0x1F8) = ranges[index * 2 + 1];
    *(volatile u32 *)(channel + 0x10) = 0;
}
