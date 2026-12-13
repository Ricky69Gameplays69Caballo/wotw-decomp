typedef unsigned int u32;

extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32 state);
extern "C" void func_8008EEF8(u32 channel, void *callback_slot);

extern "C" __attribute__((section(".text.func_8008F668")))
u32 func_8008F668(u32 channel, u32 callback) {
    volatile u32 *callbacks = (volatile u32 *)0x801EE120;
    volatile u32 *slot = callbacks + channel * 16;
    const u32 interrupt_state = OSDisableInterrupts();
    const u32 previous = *slot;
    *slot = callback;

    if (channel == 2)
        func_8008EEF8(0, (void *)callbacks);
    else
        func_8008EEF8(channel, (void *)slot);

    OSRestoreInterrupts(interrupt_state);
    return previous;
}
