#include "types.h"

extern "C" {
void func_800C2A64(void);

// Run the active frontend mode transition only while its pending-state flag
// is set.
void func_800C2310(void) {
    if (*(const volatile u32 *)0x80259770 != 0) {
        func_800C2A64();
    }
}
}
