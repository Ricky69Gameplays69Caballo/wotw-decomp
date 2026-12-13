#include "types.h"

extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32 state);
extern "C" void func_800CEAE8(void *resource);

// Unlink a renderer context from the global update queue and release its resource.
extern "C" __attribute__((section(".text.func_800D00C8")))
void func_800D00C8(volatile u8 *context) {
    const u32 interrupt_state = OSDisableInterrupts();
    volatile u32 *head = (volatile u32 *)0x80259EA8;
    if ((u32)context == *head) {
        const u32 next = *(volatile u32 *)context;
        *head = next;
        if (next)
            *(volatile u32 *)(next + 4) = 0;
    } else {
        const u32 next = *(volatile u32 *)context;
        const u32 previous = *(volatile u32 *)(context + 4);
        *(volatile u32 *)previous = next;
        if (next)
            *(volatile u32 *)(next + 4) = previous;
    }
    OSRestoreInterrupts(interrupt_state);
    func_800CEAE8((void *)(u32)*(volatile u32 *)(context + 8));
}
