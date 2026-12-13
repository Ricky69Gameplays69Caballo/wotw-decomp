typedef unsigned int u32;
typedef int s32;

extern "C" u32 func_8000650C(void *condition, u32 mode, u32 player);
extern "C" void StartFeSound__6CAudioi(void *audio, s32 sound);
extern "C" void func_80027ED0(void *self);

extern "C" u32 func_80027E1C(void *self) {
    volatile u32 game = *(volatile u32 *)0x801A5B44;
    for (u32 player = 0; player < 4; ++player) {
        game = *(volatile u32 *)0x801A5B44;
        void *condition = *(void **)(game + 0x4FC);
        u32 first_result = func_8000650C(condition, 1, player);
        if (first_result != 0) {
            game = *(volatile u32 *)0x801A5B44;
            StartFeSound__6CAudioi(*(void **)(game + 0x2D894), 0x13);
            func_80027ED0(self);
            return 4;
        }
        game = *(volatile u32 *)0x801A5B44;
        condition = *(void **)(game + 0x4FC);
        u32 second_result = func_8000650C(condition, 2, player);
        if (second_result != 0) {
            game = *(volatile u32 *)0x801A5B44;
            StartFeSound__6CAudioi(*(void **)(game + 0x2D894), 0x13);
            *(volatile u32 *)((u32)self + 0x20) = first_result;
        }
    }
    return 13;
}
