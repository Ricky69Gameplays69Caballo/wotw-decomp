typedef unsigned int u32;
extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32 state);
extern "C" u32 __OSMaskInterrupts(u32 mask);
extern "C" int func_8008F6E4(int channel);

extern "C" __attribute__((section(".text.EXISelect")))
int EXISelect(int channel, u32 device_id, u32 frequency) {
    volatile u32 *device = (volatile u32 *)(0x801EE120u + (u32)channel * 0x40u);
    u32 irq_state = OSDisableInterrupts();
    u32 flags = device[3];
    volatile u32 *reg;
    u32 mode;
    if ((flags & 0x04u) != 0)
        goto fail;
    if (channel != 2) {
        if (device_id == 0 && (flags & 0x08u) == 0 && func_8008F6E4(channel) == 0)
            goto fail;
        flags = device[3];
        if ((flags & 0x10u) == 0 || device[6] != device_id)
            goto fail;
    }
    device[3] = device[3] | 0x04u;
    reg = (volatile u32 *)(0xCC006800u + (u32)channel * 0x14u);
    mode = device_id < 32 ? (1u << device_id) : 0;
    *reg = (*reg & 0x405u) | (mode << 7) | (frequency << 4);
    if ((device[3] & 0x08u) != 0) {
        if (channel == 0)
            __OSMaskInterrupts(0x00100000u);
        else if (channel == 1)
            __OSMaskInterrupts(0x00020000u);
    }
    OSRestoreInterrupts(irq_state);
    return 1;
fail:
    OSRestoreInterrupts(irq_state);
    return 0;
}
