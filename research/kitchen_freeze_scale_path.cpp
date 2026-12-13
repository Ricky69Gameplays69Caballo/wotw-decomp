#include "types.h"

extern "C" {
extern void *g_pGameGlob;

// Freeze-effect scale interpolation and counter route, DOL 0x8006F450-0x8006F4D0.
__attribute__((section(".text.ProcessKitchenFreezeScalePath")))
u32 ProcessKitchenFreezeScalePath(void *event) {
    u8 *e = static_cast<u8 *>(event);
    u8 *game = static_cast<u8 *>(g_pGameGlob);
    u8 *effectSystem = reinterpret_cast<u8 *>(*(volatile u32 *)(game + 0x2D888));

    *(volatile f32 *)(effectSystem + 0x9C) = *(volatile f32 *)(effectSystem + 0x98);
    volatile f32 frame = (f32)e[9];
    volatile f32 scaled = frame * *(volatile f32 *)0x800F61F0;
    volatile f32 progress = scaled / *(volatile f32 *)0x800F61F4;
    *(volatile f32 *)(effectSystem + 0x98) = progress + *(volatile f32 *)0x800F61DC;

    u8 next = (u8)(e[9] + 1u);
    e[9] = next;
    return next == 0x34 ? 0x8006F4D0u : 0x8006F59Cu;
}
}
