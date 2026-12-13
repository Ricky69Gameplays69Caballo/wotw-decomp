#include "types.h"

extern "C" {

// Count the 64 controller/configuration records in state 0x80208D1C whose
// active mode field equals 2.
s32 func_800C5354() {
    const volatile u32 *records = (const volatile u32 *)0x80208D1C;
    s32 count = 0;
    for (u32 i = 0; i < 64; ++i) {
        if (records[i] == 2) {
            ++count;
        }
    }
    return count;
}

}
