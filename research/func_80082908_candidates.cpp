typedef unsigned char u8;
typedef signed char s8;
typedef signed int s32;

extern "C" s32 func_80082908(const u8 *left, const u8 *right) {
    const volatile u8 *characterFlags = (const volatile u8 *)0x800F6CA1;

    for (;;) {
        u8 originalLeft = *left;
        u8 originalRight = *right;
        s32 leftCharacter = (s8)originalLeft;
        if (leftCharacter == 0) {
            break;
        }

        s32 rightCharacter = (s8)originalRight;
        if ((characterFlags[leftCharacter] & 1) != 0) {
            leftCharacter += 0x20;
        }
        if ((characterFlags[rightCharacter] & 1) != 0) {
            rightCharacter += 0x20;
        }
        if (leftCharacter != rightCharacter) {
            break;
        }
        ++left;
        ++right;
    }

    s32 leftResult = *left;
    s32 rightResult = *right;
    if ((characterFlags[(u8)leftResult] & 1) != 0) {
        leftResult += 0x20;
    }
    if ((characterFlags[(u8)rightResult] & 1) != 0) {
        rightResult += 0x20;
    }
    return leftResult - rightResult;
}
