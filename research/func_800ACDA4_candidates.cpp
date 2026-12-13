#include "types.h"

extern "C" {
void func_800ACD40(void *object, u32 flags);
void func_800ACD74(void *object, u32 flags);
void func_800ACDA4(void *object, u32 flags);

// Eight consecutive concrete-object initializers occupy this 0x180-byte range.
void func_800ACDA4(void *object, u32 flags) {
    *(volatile u32 *)object = 0x80191AB8;
    func_800ACD40(object, flags);
}
void func_800ACDD4(void *object, u32 flags) {
    *(volatile u32 *)object = 0x80191A98;
    func_800ACD74(object, flags);
}
void func_800ACE04(void *object, u32 flags) {
    *(volatile u32 *)object = 0x80191A78;
    func_800ACD74(object, flags);
}
void func_800ACE34(void *object, u32 flags) {
    *(volatile u32 *)object = 0x80191A58;
    func_800ACD74(object, flags);
}
void func_800ACE64(void *object, u32 flags) {
    *(volatile u32 *)object = 0x80191A38;
    func_800ACD74(object, flags);
}
void func_800ACE94(void *object, u32 flags) {
    *(volatile u32 *)object = 0x80191A18;
    func_800ACDA4(object, flags);
}
void func_800ACEC4(void *object, u32 flags) {
    *(volatile u32 *)object = 0x801919F8;
    func_800ACDA4(object, flags);
}
void func_800ACEF4(void *object, u32 flags) {
    *(volatile u32 *)object = 0x801919D8;
    func_800ACDA4(object, flags);
}
}
