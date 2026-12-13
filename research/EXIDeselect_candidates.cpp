typedef unsigned int u32;
extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32 state);
extern "C" u32 __OSUnmaskInterrupts(u32 mask);
extern "C" int func_8008F6E4(int channel);

extern "C" __attribute__((section(".text.EXIDeselect")))
int EXIDeselect(int channel) {
    volatile u32 *device = (volatile u32 *)(0x801EE120u + (u32)channel * 0x40u);
    u32 irq_state = OSDisableInterrupts();
    u32 flags = device[3];
    if ((flags & 0x04u) == 0) {
        OSRestoreInterrupts(irq_state);
        return 0;
    }
    device[3] = flags & ~0x04u;
    volatile u32 *reg = (volatile u32 *)(0xCC006800u + (u32)channel * 0x14u);
    u32 old_reg = *reg;
    *reg = old_reg & 0x405u;
    if ((device[3] & 0x08u) != 0) {
        if (channel == 0)
            __OSUnmaskInterrupts(0x00100000u);
        else if (channel == 1)
            __OSUnmaskInterrupts(0x00020000u);
    }
    OSRestoreInterrupts(irq_state);
    if (channel != 2 && (old_reg & 0x80u) != 0)
        return func_8008F6E4(channel) != 0;
    return 1;
}
