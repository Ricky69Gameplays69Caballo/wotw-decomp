#include "types.h"

extern "C" {
extern void *g_pGameGlob;
extern u32 u8FramesPerSecond;
void RemoveControlPoint__7CCameraUc(void *camera, u32 controlPoint);

// At freeze phase 52, choose a four- or eight-second delay based on active
// players' effect records, removing the temporary camera point when clear.
__attribute__((section(".text.ProcessKitchenFreezeCameraTransitionPath")))
u32 ProcessKitchenFreezeCameraTransitionPath(void *event) {
    u8 *e = static_cast<u8 *>(event);
    u8 *game = static_cast<u8 *>(g_pGameGlob);
    u8 *effectSystem = reinterpret_cast<u8 *>(*(volatile u32 *)(game + 0x2D888));
    e[8] = 4;

    u32 clear = 1;
    u32 playerCount = game[0x2D874];
    for (u32 i = 0; i < playerCount; ++i) {
        u32 playerState = *(volatile u32 *)(game + i * 0xB400u + 0xB8A8u);
        if (playerState != 0 && *(volatile u32 *)(effectSystem + 0x88 + i * 4) == 0)
            clear = 0;
    }

    if (clear != 0) {
        *(volatile u32 *)(e + 0x0C) = u8FramesPerSecond * 4u;
        void *camera = reinterpret_cast<void *>(*(volatile u32 *)(game + 0x2D878));
        RemoveControlPoint__7CCameraUc(camera, e[0xDC]);
        e[0xDC] = 0xC7;
        return 0x8006F674u;
    }

    *(volatile u32 *)(e + 0x0C) = u8FramesPerSecond * 8u;
    return 0x8006F674u;
}
}
