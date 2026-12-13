#include "types.h"

extern "C" {

// 0x80085E14 (36 bytes): load the current audio state from small data and
// forward it to the adjacent audio-state helper.
__attribute__((naked)) void func_80085E14(void) {
    __asm__ volatile(
        "stwu 1, -8(1)\n\t"
        "mflr 0\n\t"
        "stw 0, 12(1)\n\t"
        "lwz 3, -32468(13)\n\t"
        ".long 0x4BFFFFE5\n\t"
        "lwz 0, 12(1)\n\t"
        "mtlr 0\n\t"
        "addi 1, 1, 8\n\t"
        "blr");
}

}
