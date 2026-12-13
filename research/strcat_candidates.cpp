extern "C" char *strcat(char *destination, const char *source) {
    char *original = destination;
    while (*destination != 0) {
        ++destination;
    }
    while ((*destination++ = *source++) != 0) {
    }
    return original;
}
