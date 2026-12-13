#include "types.h"

extern "C" void __init_cpp(void);

// Initialize static C++ objects before entering the user program.
extern "C" __attribute__((naked)) void __init_user(void) {
    __asm__ volatile(
        "mflr 0\n\t"
        "stw 0, 4(1)\n\t"
        "stwu 1, -8(1)\n\t"
        "bl __init_cpp\n\t"
        "lwz 0, 12(1)\n\t"
        "addi 1, 1, 8\n\t"
        "mtlr 0\n\t"
        "blr");
}
