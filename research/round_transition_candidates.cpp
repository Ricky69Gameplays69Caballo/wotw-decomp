typedef unsigned int u32;
typedef unsigned char u8;

extern "C" void PostEvent__13CEventManagerUiUiUi(void *manager, u32 event,
                                                    u32 arg0, u32 arg1);

static volatile u32 *const s_game_global = (volatile u32 *)0x801A5B44;

// 0x80027ED0: clear the round-state latch and notify the event manager that
// the transition is ready to advance.
extern "C" void func_80027ED0(void) {
    u8 *game = (u8 *)(*s_game_global);
    u32 state = *(volatile u32 *)(game + 0x518);
    *(volatile u32 *)(state + 0x5D0) = 0;
    PostEvent__13CEventManagerUiUiUi(
        (void *)*(volatile u32 *)(game + 0x2D884), 0x102, 3, 0);
}
