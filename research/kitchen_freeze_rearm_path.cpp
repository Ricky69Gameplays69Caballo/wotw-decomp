#include "types.h"

extern "C" {
extern u32 u8FramesPerSecond;
u32 TIME_GetElapsedGameTime__Fv();
u32 BoundedRandom__FUlUl(u32 minimum, u32 maximum);

// Phase-3 countdown and randomized deadline rearm, DOL 0x8006F5BC-0x8006F5FC.
__attribute__((section(".text.ProcessKitchenFreezeRearmPath")))
u32 ProcessKitchenFreezeRearmPath(void *event) {
    u8 *e = static_cast<u8 *>(event);
    u8 countdown = static_cast<u8>(e[9] - 1u);
    e[9] = countdown;
    if (countdown != 0)
        return 0x8006F674u;

    e[8] = 0;
    u32 elapsed = TIME_GetElapsedGameTime__Fv();
    u32 frames = u8FramesPerSecond;
    u32 delay = BoundedRandom__FUlUl(frames * 0x14u, frames * 0x1Eu);
    *(volatile u32 *)(e + 4) = elapsed + delay;
    return 0x8006F674u;
}
}
