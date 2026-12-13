typedef unsigned int u32;
typedef signed int s32;

extern "C" u32 EXIProbe(u32 channel);

extern "C" __attribute__((section(".text.func_8008F8D8")))
s32 func_8008F8D8(u32 channel) {
    if (EXIProbe(channel) != 0) return 1;
    const u32 timed_out = *(volatile u32 *)(0x800030C0 + channel * 4);
    return timed_out != 0 ? 0 : -1;
}
