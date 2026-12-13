typedef unsigned char u8;

extern "C" const char *func_80082C90(const char *text, const char *characters) {
    for (const char *cursor = text; *cursor != 0; ++cursor) {
        for (const char *member = characters; *member != 0; ++member) {
            if ((u8)*cursor == (u8)*member) {
                return cursor;
            }
        }
    }
    return 0;
}
