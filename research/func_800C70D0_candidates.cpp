#include "types.h"

extern "C" void func_800C6EA4(void);

extern "C" void func_800C70D0(void) {
    *(volatile u32 *)0x80259870 = 0x800C7018;
    *(volatile u32 *)0x80259874 = 0x800C7060;
    func_800C6EA4();
}
