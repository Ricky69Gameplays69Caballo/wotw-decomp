#include "types.h"

extern "C" {
void func_800C6FC8(void);

void func_800C9BA4(void *object, u32 flags) {
    *(volatile u32 *)((u8 *)object + 4) = 0x80191BF8;
    if (flags & 1) {
        func_800C6FC8();
    }
}
}
