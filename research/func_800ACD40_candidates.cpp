#include "types.h"

extern "C" {
void func_800C6FC8(void);

void func_800ACD40(void *object, u32 flags) {
    *(volatile u32 *)object = 0x80191B38;
    if (flags & 1) {
        func_800C6FC8();
    }
}
}
