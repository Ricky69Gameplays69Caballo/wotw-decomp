#include "types.h"

struct KeyValueEntry {
    s32 key;
    s32 value;
};

extern "C" void func_800C03A8(const char *format, ...);

extern "C" s32 func_800C4CF0(s32 key) {
    volatile KeyValueEntry *entries = (volatile KeyValueEntry *)0x80208E1C;
    for (u32 i = 0; i < 64; ++i) {
        if (entries[i].key == key) {
            entries[i].key = -1;
            entries[i].value = -1;
            return 1;
        }
    }
    func_800C03A8((const char *)0x800F9828, key);
    return 0;
}
