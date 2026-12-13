typedef unsigned int u32;

extern "C" void func_800800F0(void) {
    volatile u32 *counter = (volatile u32 *)0x801ED390;
    u32 elapsed = *counter;
    if (elapsed > 0x1FC00) {
        elapsed = 0x1FC00;
    }

    *counter -= elapsed;
    *(volatile u32 *)0x801ED388 = elapsed >> 10;
    *(volatile u32 *)0x801ED38C = elapsed & 0x3FF;
    *(volatile u32 *)0x80183CF0 = 2;
}
