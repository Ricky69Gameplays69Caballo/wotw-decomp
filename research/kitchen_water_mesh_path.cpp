#include "types.h"

extern "C" void func_800B1B00(void *object, void *cursor, u32 mode);
extern "C" u32 func_800B1EC4(void *cursor);

// Kitchen Process water-mesh ping-pong update, from 0x8006EE38 through
// 0x8006EF3C. Renderer cursor traversal is delegated to the original helpers.
extern "C" __attribute__((section(".text.ProcessKitchenWaterMeshPath")))
u32 ProcessKitchenWaterMeshPath(void *event) {
    u8 *state = (u8 *)event;
    for (u32 mesh = 0; mesh != 3; ++mesh) {
        const u32 range = mesh == 2 ? 0x60u : 0x50u;
        u32 cursor[16];
        func_800B1B00((void *)*(volatile u32 *)(state + 0x1c + mesh * 4), cursor, 4);
        while (func_800B1EC4(cursor) != 0) {
            const u32 count = *(volatile u32 *)((u8 *)cursor + 0x34);
            // The PPC code loads the row pointer from SP+0x40 while the cursor
            // begins at SP+8, so this is cursor+0x38.
            u8 *entry = (u8 *)*(volatile u32 *)((u8 *)cursor + 0x38);
            for (u32 i = 0; i < count; ++i, entry += 4) {
                *(volatile u16 *)(entry + 2) = (u16)(*(volatile u16 *)(entry + 2) - (range >> 1));
                if (mesh == 1) {
                    u16 frame = *(volatile u16 *)(state + 0xc8) >> 1;
                    u16 value = *(volatile u16 *)entry;
                    *(volatile u16 *)entry = *(volatile u32 *)(state + 0xcc) != 0
                        ? (u16)(value + frame) : (u16)(value - frame);
                }
            }
        }
        *(volatile u16 *)(state + 0xd2 + mesh * 2) =
            (u16)(*(volatile u16 *)(state + 0xd2 + mesh * 2) + range);
        u16 phase = *(volatile u16 *)(state + 0xda);
        u16 frame = *(volatile u16 *)(state + 0xc8);
        *(volatile u16 *)(state + 0xda) = *(volatile u32 *)(state + 0xcc) != 0
            ? (u16)(phase + frame) : (u16)(phase - frame);
    }
    return 0x8006EF3Cu;
}
