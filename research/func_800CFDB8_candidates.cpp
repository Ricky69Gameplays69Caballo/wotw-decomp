#include "types.h"

extern "C" void func_800D0204(volatile u8 *context);

// Dispatch each context in the global renderer update queue.
extern "C" __attribute__((section(".text.func_800CFDB8")))
void func_800CFDB8(void) {
    volatile u8 *context = (volatile u8 *)*(volatile u32 *)0x80259EA8;
    while (context) {
        func_800D0204(context);
        context = (volatile u8 *)*(volatile u32 *)context;
    }
}
