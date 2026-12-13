#include "types.h"

struct KeyValueEntry {
    s32 key;
    s32 value;
};

extern "C" s32 func_800C4CBC(s32 key) {
    const volatile KeyValueEntry *entries =
        (const volatile KeyValueEntry *)0x80208E1C;
    for (u32 i = 0; i < 64; ++i) {
        if (entries[i].key == key) {
            return entries[i].value;
        }
    }
    return -1;
}
