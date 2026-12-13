#include "types.h"

extern "C" {
u32 func_800B1AA8(u32 size);
void *memcpy(void *destination, const void *source, u32 size);

// Resolve a renderer record's payload buffer, allocating and copying it once.
u32 func_800B1BE0(void *outCount, void *outStride, void *record,
                  const void *inputRecord, u32 flags) {
    const u8 *input = static_cast<const u8 *>(inputRecord);
    u8 *output = static_cast<u8 *>(record);
    u32 count = *(const volatile u16 *)(input + 2);
    u32 stride = input[0];
    *(volatile u32 *)outCount = count;
    *(volatile u32 *)outStride = stride;

    u32 buffer = *(volatile u32 *)(output + 4);
    if (buffer == 0) {
        u32 size = (count * stride + 0x1Fu) & ~0x1Fu;
        buffer = func_800B1AA8(size);
        if (buffer != 0)
            memcpy(reinterpret_cast<void *>(buffer),
                   reinterpret_cast<const void *>(*(const volatile u32 *)(input + 4)), size);
        *(volatile u32 *)(output + 0) = flags;
        *(volatile u32 *)(output + 0x0C) = size;
        *(volatile u32 *)(output + 4) = buffer;
        *(volatile u32 *)(output + 8) = *(const volatile u32 *)(input + 4);
    }
    return buffer;
}
}
