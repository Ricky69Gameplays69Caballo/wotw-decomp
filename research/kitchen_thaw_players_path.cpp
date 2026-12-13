#include "types.h"

extern "C" void *g_pGameGlob;
extern "C" void UnFreezePlayer__11CPlayerAnim(void *animation);

// Kitchen Process state 0x031Axxxx releases every currently active player's
// frozen animation before continuing at 0x8006F2DC.
extern "C" __attribute__((section(".text.ProcessKitchenUnfreezePlayersPath")))
u32 ProcessKitchenUnfreezePlayersPath(void *event) {
    const u32 event_state = *(volatile u32 *)((u8 *)event + 8);
    if ((event_state & 0xFFFF0000u) == 0x031A0000u) {
        u8 *game = (u8 *)g_pGameGlob;
        const u32 player_count = game[0x2D874];
        for (u32 i = 0; i < player_count; ++i) {
            u8 *player = game + i * 0xB400u;
            if (*(volatile u32 *)(player + 0xB8A8) != 0)
                UnFreezePlayer__11CPlayerAnim(player + 0xE5C);
        }
    }
    return 0x8006F2DCu;
}
