#include "types.h"

extern "C" {
extern void *g_pGameGlob;
void StartLevelSound__6CAudioi(void *position, void *audio, u32 sound);
void musunk_FUN_8007c274(void *eventHandle, void *position);
void musunk_FUN_8007c2f0(void *position);

// Phase-4 timer expiry and return to freeze phase 3, DOL 0x8006F600-0x8006F674.
__attribute__((section(".text.ProcessKitchenFreezeDelayExpiryPath")))
u32 ProcessKitchenFreezeDelayExpiryPath(void *event, void *scratchPosition) {
    u8 *e = static_cast<u8 *>(event);
    u32 remaining = *(volatile u32 *)(e + 0x0C) - 1u;
    *(volatile u32 *)(e + 0x0C) = remaining;
    if (remaining != 0)
        return 0x8006F674u;

    e[8] = 3;
    e[9] = 0x34;
    u8 *game = static_cast<u8 *>(g_pGameGlob);
    u8 *effectSystem = reinterpret_cast<u8 *>(*(volatile u32 *)(game + 0x2D888));
    *(volatile u32 *)(effectSystem + 0x84) = remaining;
    if (*(volatile u32 *)(e + 0xBC) != 0)
        return 0x8006F674u;

    void *audio = reinterpret_cast<void *>(*(volatile u32 *)(game + 0x2D894));
    StartLevelSound__6CAudioi(scratchPosition, audio, 0);
    musunk_FUN_8007c274(e + 0xC0, scratchPosition);
    musunk_FUN_8007c2f0(scratchPosition);
    *(volatile u32 *)(e + 0xBC) = 1;
    return 0x8006F674u;
}
}
