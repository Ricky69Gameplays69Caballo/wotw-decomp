typedef unsigned int u32;

extern "C" u32 func_8008F6E4(u32 channel);
extern "C" u32 func_80090524(u32 channel, u32 mode, u32 *result);
extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32 state);
extern "C" u32 func_8008F620(u32 channel, u32 interrupt, u32 tcint, u32 extint);
extern "C" void __OSUnmaskInterrupts(u32 mask);

extern "C" __attribute__((section(".text.func_8008F98C")))
u32 func_8008F98C(u32 channel, u32 callback) {
    volatile u32 *device = (volatile u32 *)(0x801EE120 + channel * 0x40);
    u32 probe_result = func_8008F6E4(channel);
    if (probe_result != 0 && device[0x20 / 4] == 0) {
        u32 ignored;
        (void)func_80090524(channel, 0, &ignored);
    }

    const u32 interrupt_state = OSDisableInterrupts();
    if (device[0x20 / 4] == 0) {
        OSRestoreInterrupts(interrupt_state);
        return 0;
    }

    const u32 selection_state = OSDisableInterrupts();
    if ((device[0x0C / 4] & 0x08) != 0 || func_8008F6E4(channel) == 0) {
        OSRestoreInterrupts(selection_state);
        OSRestoreInterrupts(interrupt_state);
        return 0;
    }

    (void)func_8008F620(channel, 1, 0, 0);
    device[0x08 / 4] = callback;
    __OSUnmaskInterrupts(0x00100000 >> (channel * 3));
    device[0x0C / 4] |= 0x08;
    OSRestoreInterrupts(selection_state);
    OSRestoreInterrupts(interrupt_state);
    return 1;
}
