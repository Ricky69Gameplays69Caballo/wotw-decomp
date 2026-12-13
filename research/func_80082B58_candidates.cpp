typedef unsigned int u32;
typedef unsigned char u8;

extern "C" u32 func_80082B58(const char *text) {
    const char *cursor = text;
    while (*cursor != 0) {
        ++cursor;
    }
    return (u32)(cursor - text);
}
