typedef unsigned char u8;

extern "C" char *strcpy(char *destination, const char *source) {
    char *original = destination;
    volatile char *out = destination;
    while ((*out++ = *source++) != 0) {
    }
    return original;
}
