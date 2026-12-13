typedef unsigned int u32;

extern "C" __attribute__((section(".text.func_8008EAF0")))
u32 func_8008EAF0(const volatile u32 *object) {
    u32 entry = object[0x2F0 / 4];
    while (entry != 0) {
        const u32 owner = *(const volatile u32 *)(entry + 8);
        if (owner == 0) return 0;
        if (owner == (u32)object) return 1;
        entry = *(const volatile u32 *)(owner + 0x2F0);
    }
    return 0;
}
