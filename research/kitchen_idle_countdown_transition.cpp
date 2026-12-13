#include "types.h"

extern "C" {
extern void *g_pGameGlob;
u32 TIME_GetElapsedGameTime__Fv();
u32 AddControlPoint__7CCameraP5Vec3FT1b(void *camera, void *destination, void *source,
                                         u32 enabled, u32 flags);
void StartLevelSound__6CAudioi(void *position, void *audio, u32 sound);
void musunk_FUN_8007c2f0(void *position);

// Kitchen idle-state deadline transition at the 0x8006F314 path entry.
__attribute__((section(".text.ProcessKitchenIdleCountdownTransitionPath")))
void ProcessKitchenIdleCountdownTransitionPath(void *event, void *scratchPosition) {
    u8 *e = static_cast<u8 *>(event);
    u8 *game = static_cast<u8 *>(g_pGameGlob);
    u32 now = TIME_GetElapsedGameTime__Fv();
    if (now < *(volatile u32 *)(e + 4))
        return;
    if (*(volatile u32 *)(game + 0x2D89C) != 0)
        return;

    e[8] = 1;
    e[9] = 0x78;
    if (e[0xDC] == 0xC7) {
        u8 *camera = reinterpret_cast<u8 *>(*(volatile u32 *)(game + 0x2D878));
        e[0xDC] = (u8)AddControlPoint__7CCameraP5Vec3FT1b(
            camera, e + 0xA8, e + 0xA8, 1, 0);
    }

    void *audio = reinterpret_cast<void *>(*(volatile u32 *)(game + 0x2D894));
    StartLevelSound__6CAudioi(scratchPosition, audio, 2);
    musunk_FUN_8007c2f0(scratchPosition);
}
}
