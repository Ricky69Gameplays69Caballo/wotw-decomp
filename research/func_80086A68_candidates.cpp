typedef unsigned char u8;
typedef unsigned int u32;

extern "C" u8 *func_80086A68(const u8 *text, int character, u32 count) {
    u8 target = (u8)character;
    while (count != 0) {
        if (*text == target) {
            return (u8 *)text;
        }
        ++text;
        --count;
    }
    return 0;
}
