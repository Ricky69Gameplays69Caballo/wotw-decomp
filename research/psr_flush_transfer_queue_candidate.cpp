#include "types.h"

extern "C" {
void PpcMemcpy(void *destination, const void *source, u32 size);
void func_80089D50(void *address, u32 size);
void func_80089DAC(void *address, u32 size);

// Drain the renderer's deferred transfer list, then clear its queue counters.
void func_800B19B8(void) {
    volatile s32 *pending = (volatile s32 *)0x80188654;
    u8 *node = (u8 *)*(volatile u32 *)0x80188650;

    if (*pending > 0 && node != 0) {
        do {
            u32 count = *(volatile u32 *)(node + 8);
            u8 *entry = (u8 *)*(volatile u32 *)(node + 0x0C);
            for (u32 i = 0; i < count; ++i, entry += 0x10) {
                u32 flags = *(volatile u32 *)(entry + 0);
                const void *source = (const void *)*(volatile u32 *)(entry + 4);
                void *destination = (void *)*(volatile u32 *)(entry + 8);
                u32 size = *(volatile u32 *)(entry + 0x0C);
                if (source != 0) {
                    PpcMemcpy(destination, source, size);
                    if ((flags & 0x4000u) != 0)
                        func_80089DAC(destination, size);
                    else
                        func_80089D50(destination, size);
                }
            }

            u8 *next = (u8 *)*(volatile u32 *)(node + 0);
            u8 *owner = (u8 *)*(volatile u32 *)(node + 4);
            *(volatile u32 *)(node + 0x0C) = 0;
            *(volatile u32 *)(node + 4) = 0;
            *(volatile u32 *)(node + 0) = 0;
            *(volatile u32 *)(owner + 4) = 0;
            node = next;
        } while (node != 0);
    }

    *pending = 0;
    *(volatile u32 *)0x80188658 = 0;
}
}
