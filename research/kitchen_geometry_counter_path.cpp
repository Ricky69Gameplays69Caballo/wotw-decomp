#include "types.h"

extern "C" void func_800B1B00(void *object, void *cursor, u32 mode);
extern "C" u32 func_800B1EC4(void *cursor);

// Kitchen geometry row adjustment and effect-counter advance, DOL
// 0x8006EF3C-0x8006EFBC. The cursor helpers remain external dependencies.
extern "C" __attribute__((section(".text.ProcessKitchenGeometryCounterPath")))
u32 ProcessKitchenGeometryCounterPath(void *event, void *game) {
    u8 *state = (u8 *)event;
    u8 *globals = (u8 *)game;
    u32 scene = *(volatile u32 *)(globals + 0x2D888);
    if (*(volatile u32 *)(scene + 0x84) != 0)
        return 0x8006F09Cu;

    u32 geometry = state[0x18];
    u32 *geometry_table = (u32 *)*(volatile u32 *)(globals + 0x1E8);
    u32 cursor[16];
    func_800B1B00((void *)(geometry_table + geometry * 0x9C / 4), cursor, 4);
    while (func_800B1EC4(cursor) != 0) {
        u32 count = *(volatile u32 *)((u8 *)cursor + 0x34);
        u8 *entry = (u8 *)*(volatile u32 *)((u8 *)cursor + 0x38);
        for (u32 i = 0; i < count; ++i, entry += 4)
            *(volatile u16 *)(entry + 2) =
                (u16)(*(volatile u16 *)(entry + 2) - 24u);
    }

    u8 phase = (u8)(state[0xD0] + 1u);
    *(volatile u16 *)(state + 0xD8) =
        (u16)(*(volatile u16 *)(state + 0xD8) + 0x30u);
    if (phase == 0x3C)
        phase = 0;
    state[0xD0] = phase;
    return phase % 30u == 0 ? 0x8006F00Cu : 0x8006F040u;
}
