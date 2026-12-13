#include "types.h"

extern "C" {
extern void *g_pGameGlob;
void CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
    void *effectSystem, u32 effectId, void *position, f32 scale,
    u32 flags, void *matrix, u32 priority, void *userData);
void StopEvent__6CAudioPv(void *audio, void *eventHandle);
void StartLevelSound__6CAudioi(void *position, void *audio, u32 sound);
void musunk_FUN_8007c2f0(void *position);

// Kitchen countdown expiry and freeze-state entry, DOL 0x8006F390-0x8006F450.
__attribute__((section(".text.ProcessKitchenCountdownExpiryPath")))
void ProcessKitchenCountdownExpiryPath(void *event, void *scratchPosition) {
    u8 *e = static_cast<u8 *>(event);
    u8 remaining = (u8)(e[9] - 1u);
    e[9] = remaining;
    if (remaining != 0)
        return;

    e[8] = 2;
    u8 *game = static_cast<u8 *>(g_pGameGlob);
    u8 *effectSystem = reinterpret_cast<u8 *>(*(volatile u32 *)(game + 0x2D888));
    *(volatile f32 *)(effectSystem + 0x98) = *(volatile f32 *)0x800F61DC;
    *(volatile f32 *)(effectSystem + 0x9C) = *(volatile f32 *)0x800F61E0;
    CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
        effectSystem, 0x0D, 0, *(volatile f32 *)0x800F61D0, 0, 0, 0, 0);

    if (*(volatile u32 *)(e + 0xBC) == 0)
        return;

    void *audio = reinterpret_cast<void *>(*(volatile u32 *)(game + 0x2D894));
    StopEvent__6CAudioPv(audio, e + 0xC0);
    *(volatile u32 *)(e + 0xBC) = 0;
    StartLevelSound__6CAudioi(scratchPosition, audio, 5);
    musunk_FUN_8007c2f0(scratchPosition);
}
}
