#include "types.h"

struct ThreeHalfwords {
    u16 value;
    u16 zero0;
    u16 zero1;
};

extern "C" s32 func_800CCF84(u32 first, const ThreeHalfwords *packet);

extern "C" s32 func_800C4F84(u32 first, u32 encoded) {
    ThreeHalfwords packet;
    packet.value = (u16)(encoded >> 24);
    packet.zero0 = 0;
    packet.zero1 = 0;
    return func_800CCF84(first, &packet);
}
