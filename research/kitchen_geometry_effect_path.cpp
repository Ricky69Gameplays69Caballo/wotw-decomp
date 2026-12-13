#include "types.h"

extern "C" {
u32 ProcessKitchenGeometryCounterPath(void *event, void *game);
void func_8004DFCC(void *effectSystem, u32 type, f32 scale, u32 arg4,
                   u32 arg5, void *position, u32 effectId, u32 arg8);

// Compose the geometry counter gate with its two periodic effect spawns.
__attribute__((section(".text.ProcessKitchenGeometryEffectPath")))
u32 ProcessKitchenGeometryEffectPath(void *event, void *game) {
    u8 *e = static_cast<u8 *>(event);
    u8 *g = static_cast<u8 *>(game);
    u32 route = ProcessKitchenGeometryCounterPath(event, game);
    if (route == 0x8006F09Cu)
        return route;

    u8 *effectSystem = reinterpret_cast<u8 *>(*(volatile u32 *)(g + 0x2D888));
    if (route == 0x8006F00Cu)
        func_8004DFCC(effectSystem, 7, *(volatile f32 *)0x800F61D4,
                      0, 0, e + 0x28, 0x77, 0);

    if (e[0xD0] % 20u == 0)
        func_8004DFCC(effectSystem, 7, *(volatile f32 *)0x800F61D8,
                      0, 0, e + 0x68, 0x3B, 0);
    return 0x8006F09Cu;
}
}
