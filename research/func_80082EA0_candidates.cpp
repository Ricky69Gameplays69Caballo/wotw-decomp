typedef unsigned int u32;
typedef unsigned char u8;

extern "C" void func_80082EA0(u8 *text) {
    u32 length = 0;
    while (text[length] != 0) {
        ++length;
    }

    u32 left = 0;
    u32 right = length;
    while (left < right) {
        --right;
        u8 byte = text[left];
        text[left] = text[right];
        text[right] = byte;
        ++left;
    }
}
