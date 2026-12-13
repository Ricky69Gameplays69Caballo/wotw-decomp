#include "types.h"

struct KeyValueEntry {
    s32 key;
    s32 value;
};

extern "C" s32 func_800C4C84(s32 value) {
    const volatile KeyValueEntry *entries =
        (const volatile KeyValueEntry *)0x80208E1C;
    for (u32 i = 0; i < 64; ++i) {
        if (entries[i].value == value) {
            return entries[i].key;
        }
    }
    return -1;
}
