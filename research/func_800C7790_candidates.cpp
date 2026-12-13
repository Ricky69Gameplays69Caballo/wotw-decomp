#include "types.h"

extern "C" {
void func_800C7750(int enabled, u32 mask);

// 0x800C7790: enable every configured subsystem through the shared setter.
__attribute__((naked)) void func_800C7790() {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 0xc(1)\n\t"
        "li 4, 0\n\t"
        "li 3, 1\n\t"
        "ori 4, 4, 0xffff\n\t"
        " .long 0x4BFFFFA9\n\t"
        "lwz 0, 0xc(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}
}

