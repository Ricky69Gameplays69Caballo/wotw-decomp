#include "types.h"

extern "C" u32 func_80083524(u32 service, u32 first, u32 second);

extern "C" u32 func_800C87D8(u32 first, u32 second) {
    volatile u32 *owner = (volatile u32 *)*(volatile u32 *)0x802594CC;
    return func_80083524(owner[2], first, second);
}
