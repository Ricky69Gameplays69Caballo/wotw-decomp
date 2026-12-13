#include "types.h"

extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32 state);

extern "C" __attribute__((section(".text.func_800CCE48")))
void func_800CCE48(volatile u8 *renderer_object, const volatile u32 *state) {
    const u32 interrupt_state = OSDisableInterrupts();
    volatile u32 *const destination = (volatile u32 *)(renderer_object + 0x1B6);
    for (u32 i = 0; i < 10; ++i) destination[i] = state[i];
    *(volatile u32 *)(renderer_object + 0x1C) |= 0x00020000;
    OSRestoreInterrupts(interrupt_state);
}
