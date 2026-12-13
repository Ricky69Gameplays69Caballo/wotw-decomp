#include "types.h"

extern "C" {
void func_8008254C(const char *format, ...);

// Validate a byte span against the game's active data range. The end address
// is inclusive, matching the retail routine's unsigned comparisons.
s32 func_800C0DE8(const void *buffer, u32 byte_count) {
    const u32 data_start = *(const volatile u32 *)0x80259734;
    const u32 data_end = data_start + 0x98000u;
    const u32 start = (u32)buffer;
    const u32 end = start + byte_count;

    if (start < data_start || start > data_end) {
        func_8008254C((const char *)0x800F90CC);
        return 0;
    }
    if (end < data_start || end > data_end) {
        func_8008254C((const char *)0x800F90F4);
        return 0;
    }
    return 1;
}
}
