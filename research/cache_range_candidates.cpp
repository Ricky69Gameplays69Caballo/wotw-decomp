typedef unsigned int u32;

template <u32 Operation>
static inline __attribute__((always_inline)) void cache_line_operation(u32 address) {
    switch (Operation) {
    case 0:
        __asm__ volatile ("dcbi 0, %0" : : "r"(address) : "memory");
        break;
    case 1:
        __asm__ volatile ("dcbf 0, %0" : : "r"(address) : "memory");
        break;
    case 2:
        __asm__ volatile ("dcbst 0, %0" : : "r"(address) : "memory");
        break;
    default:
        __asm__ volatile ("icbi 0, %0" : : "r"(address) : "memory");
        break;
    }
}

template <u32 Operation>
static inline __attribute__((always_inline)) void cache_range(u32 address, u32 length) {
    if (length == 0)
        return;
    u32 lines = (length + (address & 31) + 31) >> 5;
    do {
        cache_line_operation<Operation>(address);
        address += 32;
    } while (--lines != 0);
}

extern "C" __attribute__((section(".text.DCInvalidateRange")))
void DCInvalidateRange(void *address, u32 length) {
    cache_range<0>((u32)address, length);
}

extern "C" __attribute__((section(".text.DCFlushRange")))
void DCFlushRange(void *address, u32 length) {
    cache_range<1>((u32)address, length);
    if (length != 0)
        __asm__ volatile ("sc" ::: "memory");
}

extern "C" __attribute__((section(".text.func_80089D50")))
void func_80089D50(void *address, u32 length) {
    cache_range<2>((u32)address, length);
    if (length != 0)
        __asm__ volatile ("sc" ::: "memory");
}

extern "C" __attribute__((section(".text.func_80089D80")))
void func_80089D80(void *address, u32 length) {
    cache_range<1>((u32)address, length);
}

extern "C" __attribute__((section(".text.func_80089DAC")))
void func_80089DAC(void *address, u32 length) {
    cache_range<2>((u32)address, length);
}

extern "C" __attribute__((section(".text.func_80089DD8")))
void func_80089DD8(void *address, u32 length) {
    cache_range<3>((u32)address, length);
    if (length != 0)
        __asm__ volatile ("sync\n\tisync" ::: "memory");
}

extern "C" __attribute__((section(".text.func_80089E30")))
void func_80089E30(void) {
    u32 address = 0xE0000000u;
    for (u32 line = 0; line < 0x200; ++line, address += 0x20)
        __asm__ volatile ("dcbi 0, %0" : : "r"(address) : "memory");
    u32 hid2;
    __asm__ volatile ("mfspr %0, 920" : "=r"(hid2));
    hid2 &= ~0x10000000u;
    __asm__ volatile ("mtspr 920, %0" : : "r"(hid2) : "memory");
}

extern "C" __attribute__((section(".text.cache_range_seed_hid2")))
void cache_range_seed_hid2(u32 value) {
    __asm__ volatile ("mtspr 920, %0" : : "r"(value) : "memory");
}


