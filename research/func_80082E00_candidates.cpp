typedef unsigned char u8;
typedef signed char s8;
typedef signed int s32;

extern "C" void func_80082E00(s8 *text) {
    if (*text == 0) {
        return;
    }

    s8 *cursor = text;
    do {
        s32 character = *cursor;
        u8 flags = ((const volatile u8 *)0x800F6CA1)[character];
        if ((flags & 2) != 0) {
            *cursor = (s8)(character - 0x20);
        }
        ++cursor;
    } while (*cursor != 0);
}
