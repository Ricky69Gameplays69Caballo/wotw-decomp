#include "types.h"

extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32 state);

extern "C" __attribute__((section(".text.func_800CCC90")))
void func_800CCC90(volatile u8 *renderer_object, const volatile u32 *image_state) {
    const u32 interrupt_state = OSDisableInterrupts();
    volatile u8 *const saved_image = renderer_object + 0x1A6;
    for (u32 i = 0; i < 4; ++i)
        *(volatile u32 *)(saved_image + i * 4) = image_state[i];

    const u32 format = *(const volatile u16 *)((const volatile u8 *)image_state + 2);
    if (format == 10 || format == 25) {
        for (u32 offset = 0x10; offset <= 0x2C; offset += 4)
            *(volatile u32 *)(saved_image + offset) = 0;
        *(volatile u32 *)(saved_image + 0x30) = format == 10 ? 0x08000000 : 0x01000000;
        *(volatile u32 *)(saved_image + 0x34) = 0;
    }

    volatile u32 *const flags = (volatile u32 *)(renderer_object + 0x1C);
    *flags = (*flags & 0xFFFE1FFFu) | 0x00021000u;
    OSRestoreInterrupts(interrupt_state);
}
