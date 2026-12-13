#include "types.h"

extern "C" {

// Convert each native word to the byte order expected by the frontend data
// consumer. A non-positive count leaves the input untouched.
void func_800C7214(u32 *words, s32 count) {
    for (s32 i = 0; i < count; ++i) {
        u32 value = words[i];
        words[i] = ((value & 0x000000FFu) << 24) |
                   ((value & 0x0000FF00u) << 8) |
                   ((value & 0x00FF0000u) >> 8) |
                   ((value & 0xFF000000u) >> 24);
    }
}

}
