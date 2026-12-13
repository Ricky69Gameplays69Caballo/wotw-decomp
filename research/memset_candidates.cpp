typedef unsigned int u32;
typedef unsigned char u8;

extern "C" void *memset(void *destination, int value, u32 count) {
    void *original = destination;
    volatile u8 *cursor = (volatile u8 *)destination;
    u8 byte = (u8)value;
    while (count != 0) {
        *cursor++ = byte;
        --count;
    }
    return original;
}
