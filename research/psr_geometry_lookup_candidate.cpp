#include "types.h"

extern "C" {
u32 func_80082BC4(void *destination, const void *source, u32 length);
void OSReport(const char *format, ...);

// Search the PSR geometry table by its packed four-byte name. The DOL logs
// misses with the original name; helper behavior is retained at call sites.
u32 PSR_ReturnGeometryFromID(void *context, const char *name) {
    const u8 *bytes = (const u8 *)name;
    const u32 key = (u32)(s32)(s8)bytes[0] |
                    ((u32)(s32)(s8)bytes[1] << 8) |
                    ((u32)(s32)(s8)bytes[2] << 16) |
                    ((u32)(s32)(s8)bytes[3] << 24);
    u8 *ctx = (u8 *)context;
    const u32 count = *(volatile u32 *)ctx;
    const u8 *record = (const u8 *)*(volatile u32 *)(ctx + 8) + 4;
    for (u32 i = 0; i < count; ++i, record += 0x9C) {
        if (*(volatile u32 *)record == key)
            return i;
    }

    char missing_name[5];
    missing_name[4] = '\0';
    func_80082BC4(missing_name, name, 4);
    OSReport((const char *)0x800F7F88, missing_name);
    return 0;
}
}
