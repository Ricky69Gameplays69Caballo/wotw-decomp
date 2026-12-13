typedef unsigned int u32;
extern "C" u32 OSDisableInterrupts(void);
extern "C" void OSRestoreInterrupts(u32);
extern "C" u32 __OSMaskInterrupts(u32);
extern "C" u32 __OSUnmaskInterrupts(u32);
extern "C" int func_8008F6E4(int);
extern "C" u32 func_8008F620(int, int, int, int);
extern "C" int func_80090314(int, int, void *);
extern "C" int EXISelect(int, u32, u32);
extern "C" int func_8008EFEC(int, u32 *, int, int, int);
extern "C" int func_8008F3D4(int);
extern "C" int EXIDeselect(int);
extern "C" void func_8008EEF8(int, void *);
extern "C" void func_800C9264(void *, const void *, u32);

extern "C" __attribute__((section(".text.func_80090524")))
int func_80090524(int channel, u32 device_id, u32 *out) {
    volatile u32 *device = (volatile u32 *)(0x801EE120u + (u32)channel * 0x40u);
    volatile u32 *channel_cache = (volatile u32 *)(0x800030C0u + (u32)channel * 4u);
    u32 cached_id;
    int failed = 0;

    if (channel == 0 && device_id == 2 && *(volatile u32 *)0x80259A68u != 0) {
        *out = *(volatile u32 *)0x80259A68u;
        return 1;
    }

    if (channel < 2 && device_id == 0) {
        if (func_8008F6E4(channel) == 0)
            return 0;
        cached_id = device[8];
        if (cached_id == *channel_cache) {
            *out = device[7];
            return (int)device[8];
        }
        u32 irq = OSDisableInterrupts();
        if ((device[3] & 0x08u) != 0 || func_8008F6E4(channel) == 0) {
            OSRestoreInterrupts(irq);
            return 0;
        }
        func_8008F620(channel, 1, 0, 0);
        device[2] = 0;
        __OSUnmaskInterrupts(0x00100000u >> (channel * 3));
        device[3] |= 0x08u;
        OSRestoreInterrupts(irq);
        cached_id = *channel_cache;
    }

    u32 outer_irq = OSDisableInterrupts();
    void *callback = (channel < 2 && device_id == 0) ? (void *)0x800904FCu : (void *)0;
    int ready = func_80090314(channel, (int)device_id, callback);
    if (ready == 0) {
        failed = 1;
    } else if (EXISelect(channel, device_id, 0) == 0) {
        failed = 1;
    } else {
        u32 transfer_word = 0;
        if (func_8008EFEC(channel, &transfer_word, 2, 1, 0) == 0) failed = 1;
        if (func_8008F3D4(channel) == 0) failed = 1;
        if (func_8008EFEC(channel, out, 4, 0, 0) == 0) failed = 1;
        if (func_8008F3D4(channel) == 0) failed = 1;
        if (EXIDeselect(channel) == 0) failed = 1;
    }

    u32 irq;
    if (ready != 0) {
        irq = OSDisableInterrupts();
        if ((device[3] & 0x10u) != 0) {
            device[3] &= ~0x10u;
            func_8008EEF8(channel, (void *)device);
            u32 count = device[9];
            if ((int)count > 0) {
                u32 handler = device[11];
                device[9] = --count;
                if ((int)count > 0)
                    func_800C9264((void *)(device + 10), (const void *)(device + 12), count * 8u);
                ((void (*)(int, int))handler)(channel, 0);
            }
        }
        OSRestoreInterrupts(irq);
    }
    OSRestoreInterrupts(outer_irq);

    if (channel < 2 && device_id == 0) {
        irq = OSDisableInterrupts();
        if ((device[3] & 0x08u) != 0) {
            if ((device[3] & 0x10u) == 0 || device[6] != 0) {
                device[3] &= ~0x08u;
                __OSMaskInterrupts(0x00500000u >> (channel * 3));
            }
        }
        OSRestoreInterrupts(irq);
        irq = OSDisableInterrupts();
        u32 current = *channel_cache;
        if (current != cached_id) failed = 1;
        if (!failed) {
            device[7] = *out;
            device[8] = cached_id;
        }
        OSRestoreInterrupts(irq);
        if (failed) return 0;
        return (int)device[8];
    }
    return failed == 0;
}
