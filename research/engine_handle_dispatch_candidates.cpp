#include "types.h"

extern "C" {
void func_800C6EA4(void);
void func_800897C8(u32 channel, void *handle);

void func_800C6F38(void *handle) {
    if (*(volatile u32 *)0x80189DE8 == 0) {
        func_800C6EA4();
    }
    func_800897C8(0, handle);
}
void func_800C6F80(void *handle) {
    if (*(volatile u32 *)0x80189DE8 == 0) {
        func_800C6EA4();
    }
    func_800897C8(0, handle);
}
void func_800C7088(void *handle) {
    if (*(volatile u32 *)0x80189DE8 == 0) {
        func_800C6EA4();
    }
    func_800897C8(0, handle);
}
}
