typedef unsigned int u32;

extern "C" __attribute__((section(".text.func_8008F620")))
u32 func_8008F620(u32 channel, u32 enable_first, u32 enable_second, u32 enable_third) {
    volatile u32 *status = (volatile u32 *)(0xCC006800 + channel * 0x14);
    const u32 previous = *status;
    u32 updated = previous & 0x7F5;
    if (enable_first != 0) updated |= 0x002;
    if (enable_second != 0) updated |= 0x008;
    if (enable_third != 0) updated |= 0x800;
    *status = updated;
    return previous;
}
