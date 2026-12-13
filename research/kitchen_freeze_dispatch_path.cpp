#include "types.h"

extern "C" {
extern void *g_pGameGlob;
u32 ProcessKitchenFreezeScalePath(void *event);
u32 ProcessKitchenFreezeCameraTransitionPath(void *event);

// Compose the freeze-scale counter route with both DOL continuation branches:
// phase 52 enters the player/camera transition; phase 26 sets the effect gate.
__attribute__((section(".text.ProcessKitchenFreezeDispatchPath")))
u32 ProcessKitchenFreezeDispatchPath(void *event) {
    u8 *e = static_cast<u8 *>(event);
    u32 route = ProcessKitchenFreezeScalePath(event);
    if (route == 0x8006F4D0u)
        return ProcessKitchenFreezeCameraTransitionPath(event);

    if (e[9] == 0x1A) {
        u8 *game = static_cast<u8 *>(g_pGameGlob);
        u8 *effectSystem = reinterpret_cast<u8 *>(*(volatile u32 *)(game + 0x2D888));
        *(volatile u32 *)(effectSystem + 0x84) = 1;
    }
    return 0x8006F674u;
}
}
