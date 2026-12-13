#include "types.h"

extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32 state);

extern "C" __attribute__((section(".text.func_800CCA64")))
void func_800CCA64(volatile u8 *renderer_object, s32 mode) {
    const u32 interrupt_state = OSDisableInterrupts();
    volatile u16 *const state = (volatile u16 *)(renderer_object + 0x140);
    switch (mode) {
    case 0: state[0] = 2; break;
    case 1: state[0] = 1; break;
    case 2: state[0] = 0; state[1] = 0; break;
    case 3: state[0] = 0; state[1] = 1; break;
    case 4: state[0] = 0; state[1] = 2; break;
    default: break;
    }
    *(volatile u32 *)(renderer_object + 0x1C) |= 1;
    OSRestoreInterrupts(interrupt_state);
}
