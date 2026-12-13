typedef unsigned char u8;
typedef unsigned int u32;
typedef int s32;

extern "C" void PostEvent__13CEventManagerUiUiUi(void *manager, u32 event, u32 arg0, u32 arg1);

static volatile u32 *const s_game_global = (volatile u32 *)0x801A5B44;
static volatile s32 *const s_round_setting = (volatile s32 *)0x801A5C10;
static volatile u32 *const s_round_ticks = (volatile u32 *)0x801740E0;
static volatile u32 *const s_frames_per_second = (volatile u32 *)0x800FC960;

// 0x80029F08: advance the round clock and post the timeout event at its exact tick.
extern "C" void TIME_UpdateGameFrameCounter__Fv(void) {
    u8 *game = (u8 *)(*s_game_global);
    if (*(volatile u32 *)(game + 0x2D8AC) != 0 &&
        *(volatile u32 *)(game + 0x2D8B0) == 0)
        return;
    u32 ticks = *s_round_ticks + 1;
    *s_round_ticks = ticks;
    s32 setting = *s_round_setting;
    u8 state = *(volatile u8 *)(*(volatile u32 *)(game + 0x518) + 0x5BE);
    if (setting == -1 && state != 5)
        return;
    if (*(volatile u32 *)(game + 0x2B0) != 0)
        return;
    u32 target = (state == 5 ? 30u : (u32)setting) * *s_frames_per_second;
    if ((s32)ticks == (s32)target)
        PostEvent__13CEventManagerUiUiUi((void *)*(volatile u32 *)(game + 0x2D884),
                                         0x106, 0, 0);
}
