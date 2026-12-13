#include "types.h"

extern "C" {
void func_800D3F30(void *channel);
void func_800D1C48(void *channel);
void func_800D1C8C(void *channel, u32 mode);
void func_800D3F74(void *channel, u32 mode);

void func_800C7110(s32 channel_selection, s32 command) {
    if ((u32)command != 0x0000FFFF) {
        return;
    }
    if (channel_selection != 0) {
        func_800D3F30((void *)0x8020930C);
        func_800D1C48((void *)0x8020930D);
    } else {
        func_800D1C8C((void *)0x8020930D, 2);
        func_800D3F74((void *)0x8020930C, 2);
    }
}
}
