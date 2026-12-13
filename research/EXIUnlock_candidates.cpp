typedef unsigned int u32;
extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32 state);
extern "C" void func_8008EEF8(int channel, void *device);
extern "C" void func_800C9264(void *destination, const void *source, u32 bytes);

extern "C" __attribute__((section(".text.EXIUnlock")))
int EXIUnlock(int channel) {
    volatile u32 *device = (volatile u32 *)(0x801EE120u + (u32)channel * 0x40u);
    u32 irq_state = OSDisableInterrupts();
    u32 flags = device[3];
    if ((flags & 0x10u) == 0) {
        OSRestoreInterrupts(irq_state);
        return 0;
    }
    device[3] = flags & ~0x10u;
    func_8008EEF8(channel, (void *)device);
    u32 count = device[9];
    if ((int)count > 0) {
        u32 callback = device[11];
        --count;
        device[9] = count;
        if ((int)count > 0)
            func_800C9264((void *)(device + 10), (const void *)(device + 12), count * 8u);
        ((void (*)(int, int))callback)(channel, 0);
    }
    OSRestoreInterrupts(irq_state);
    return 1;
}
