typedef unsigned char u8;
typedef unsigned int u32;

extern "C" u8 *func_80082BC4(u8 *destination, const u8 *source, u32 count) {
    u8 *result = destination;
    while (count != 0) {
        u8 value = *source++;
        *destination++ = value;
        --count;
        if (value == 0) {
            while (count != 0) {
                *destination++ = 0;
                --count;
            }
            break;
        }
    }
    return result;
}
