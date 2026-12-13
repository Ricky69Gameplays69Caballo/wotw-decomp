typedef unsigned int u32;

extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32 state);
extern "C" void __OSMaskInterrupts(u32 mask);

extern "C" __attribute__((section(".text.func_8008FA98")))
u32 func_8008FA98(u32 channel) {
    volatile u32 *device = (volatile u32 *)(0x801EE120 + channel * 0x40);
    const u32 interrupt_state = OSDisableInterrupts();
    u32 flags = device[0x0C / 4];

    if ((flags & 0x08) == 0) {
        OSRestoreInterrupts(interrupt_state);
        return 1;
    }
    if ((flags & 0x10) != 0 && device[0x18 / 4] == 0) {
        OSRestoreInterrupts(interrupt_state);
        return 0;
    }

    device[0x0C / 4] = flags & ~0x08;
    __OSMaskInterrupts(0x00500000 >> (channel * 3));
    OSRestoreInterrupts(interrupt_state);
    return 1;
}
