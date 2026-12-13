typedef unsigned int u32;
typedef unsigned char u8;

extern "C" void *memcpy(void *destination, const void *source, u32 count) {
    void *original = destination;
    volatile u8 *out = (volatile u8 *)destination;
    const volatile u8 *in = (const volatile u8 *)source;
    while (count != 0) {
        *out++ = *in++;
        --count;
    }
    return original;
}
