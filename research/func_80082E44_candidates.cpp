typedef unsigned int u32;
typedef signed int s32;
typedef unsigned char u8;
typedef signed char s8;

extern "C" s32 func_80082E44(u8 *text, s32 index) {
    if (index <= 0) {
        return 1;
    }

    --index;
    if ((s32)(s8)text[index] <= 0x34) {
        return 1;
    }

    text[index] = '0';
    --index;
    while (index > 0 && text[index] == '9') {
        text[index] = '0';
        --index;
    }

    if (text[index] == '9') {
        return 0;
    }
    text[index] = (u8)(text[index] + 1);
    return 1;
}
