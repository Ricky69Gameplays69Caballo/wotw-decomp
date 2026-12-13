typedef unsigned char u8;
typedef signed char s8;
typedef signed int s32;

extern "C" s32 strcmp(const u8 *left, const u8 *right) {
    for (;;) {
        u8 leftByte = *left;
        u8 rightByte = *right;
        s32 leftSigned = (s8)leftByte;
        s32 rightSigned = (s8)rightByte;
        if (leftSigned == 0 || leftSigned != rightSigned) {
            return (s32)leftByte - (s32)rightByte;
        }
        ++left;
        ++right;
    }
}
