typedef unsigned int u32;

extern "C" u32 func_8008F6E4(u32 channel);
extern "C" u32 func_80090524(u32 channel, u32 mode, u32 *result);

extern "C" __attribute__((section(".text.EXIProbe")))
u32 EXIProbe(u32 channel) {
    volatile u32 *callback = (volatile u32 *)(0x801EE120 + channel * 0x40 + 0x20);
    if (func_8008F6E4(channel) == 0) return 0;
    if (*callback != 0) return 1;
    u32 result = 0;
    return func_80090524(channel, 0, &result) != 0;
}
