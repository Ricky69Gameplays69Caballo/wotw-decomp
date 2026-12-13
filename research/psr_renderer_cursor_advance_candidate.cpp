#include "types.h"

extern "C" {
u32 func_800B1C78(void *cursor);

// Advance one entry in a renderer data cursor and reset its per-entry state.
u32 func_800B1EC4(void *cursor) {
    u8 *state = static_cast<u8 *>(cursor);
    u8 *object = reinterpret_cast<u8 *>(*(volatile u32 *)(state + 0x10));

    u32 count = *(volatile u32 *)(object + 0x24);
    if (count == 0 || object == 0 || *(volatile u32 *)(object + 0x20) == 0)
        return 0;

    u32 index = *(volatile u32 *)(state + 0x0C) + 1;
    *(volatile u32 *)(state + 0x0C) = index;
    if (index >= count)
        return 0;

    *(volatile u32 *)(state + 0x3C) = 0;
    *(volatile u32 *)(state + 0x1C) = 0;
    *(volatile u32 *)(state + 0x20) = 0;
    *(volatile u32 *)(state + 0x24) = 0;
    *(volatile u32 *)(state + 0x28) = 0;
    *(volatile u32 *)(state + 0x2C) = 0;
    *(volatile u32 *)(state + 0x30) = 0;
    *(volatile u32 *)(state + 0x34) = 0;
    *(volatile u32 *)(state + 0x38) = 0;
    return func_800B1C78(cursor);
}
}
