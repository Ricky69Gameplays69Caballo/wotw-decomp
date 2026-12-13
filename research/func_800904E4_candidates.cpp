typedef unsigned int u32;

extern "C" __attribute__((section(".text.func_800904E4")))
u32 func_800904E4(int channel) {
    volatile u32 *device = (volatile u32 *)(0x801EE120u + (u32)channel * 0x40u);
    return device[3];
}
