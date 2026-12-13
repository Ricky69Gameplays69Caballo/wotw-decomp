#include "types.h"

extern "C" {
extern void *g_pGameGlob;
u32 TIME_GetElapsedGameTime__Fv();
void CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
    void *effectSystem, u32 effectId, void *position, f32 scale,
    u32 flags, void *matrix, u32 priority, void *userData);
u32 ProcessKitchenWaterAnimationPath(void *event);
u32 ProcessKitchenWaterMeshPath(void *event);
u32 ProcessKitchenGeometryEffectPath(void *event, void *game);
u32 ProcessKitchenStateDispatchPath(void *event, void *scratch);

// Full readable Process__10CKitchenSE behavior, composed from its recovered
// entry initialization, water/geometry updates and phase dispatcher.
void ProcessKitchenFullCandidateImpl(void *event, void *scratch) {
    u8 *e = static_cast<u8 *>(event);
    u8 *game = static_cast<u8 *>(g_pGameGlob);
    if (*(volatile u32 *)(e + 0xB8) == 0)
        *(volatile u32 *)(e + 4) = TIME_GetElapsedGameTime__Fv() + 10u;

    if (*(volatile u32 *)(e + 0xB4) != 0) {
        u8 *effectSystem = reinterpret_cast<u8 *>(*(volatile u32 *)(game + 0x2D888));
        *(volatile u32 *)(e + 0xB4) = 0;
        CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv(
            effectSystem, 0x0A, 0, *(volatile f32 *)0x800F61D0, 0, 0, 0, 0);
        e[0xD0] = 0;
        *(volatile u16 *)(e + 0xC8) = 8;
        *(volatile u32 *)(e + 0xCC) = 0;
        e[0xD1] = 0;
    }

    ProcessKitchenWaterAnimationPath(event);
    ProcessKitchenWaterMeshPath(event);
    ProcessKitchenGeometryEffectPath(event, game);
    ProcessKitchenStateDispatchPath(event, scratch);
}

// The DOL method has one explicit argument. Its 0x90-byte frame places the
// sound-position scratch vector at entry-SP - 0x48. Keep this ABI adapter small
// and pass that same frame-relative address into the readable implementation.
__attribute__((section(".text.Process__10CKitchenSE"), naked))
void Process__10CKitchenSE(void *event) {
    asm volatile(
        "stwu 1, -0x70(1)\n"
        "mflr 0\n"
        "stw 0, 0x74(1)\n"
        "addi 4, 1, 0x28\n"
        "bl ProcessKitchenFullCandidateImpl\n"
        "lwz 0, 0x74(1)\n"
        "mtlr 0\n"
        "addi 1, 1, 0x70\n"
        "blr\n");
}
}
