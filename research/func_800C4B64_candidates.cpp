#include "types.h"

extern "C" void func_800D0144(void *object);
extern "C" void func_800D01B4(void *object);
extern "C" void func_800D01C8(void *object);
extern "C" void func_800D01DC(void *object);
extern "C" void func_800D01F0(void *object);
extern "C" void func_800D04EC(void *destination, const void *source);

extern "C" __attribute__((section(".text.func_800C4B10")))
void func_800C4B10(void *object) {
    if (object == 0) return;
    u8 *const bytes = (u8 *)object;
    func_800D0144(bytes + 0x1C);
    func_800D01B4(bytes + 0x48);
    func_800D01C8(bytes + 0x54);
    func_800D01DC(bytes + 0x60);
    func_800D01F0(bytes + 0x6C);
}

extern "C" __attribute__((section(".text.func_800C4B64")))
void func_800C4B64(void *object, u32 tick, s32 unused_a, s32 unused_b) {
    func_800C4B10(object);
    if (object == 0) return;

    u8 *const bytes = (u8 *)object;
    const volatile f32 *const scalar = (const volatile f32 *)0x800F9820;
    const volatile f32 *const zero = (const volatile f32 *)0x800F9824;
    *(f32 *)(bytes + 0x2C) = scalar[0];
    *(u32 *)(bytes + 0x10) = *(u32 *)(bytes + 0x04);
    *(f32 *)(bytes + 0x14) = (f32)tick;
    *(f32 *)(bytes + 0x30) = zero[0];
    *(u32 *)(bytes + 0x34) = 1;
    *(u32 *)(bytes + 0x50) = 0;
    *(f32 *)(bytes + 0x24) = zero[0];
    *(f32 *)(bytes + 0x28) = zero[0];
    *(u32 *)(bytes + 0x5C) = 0xD8F00000;
    *(u32 *)(bytes + 0x68) = 0xD8F00000;
    *(u32 *)(bytes + 0x74) = 0xD8F00000;
    bytes[0x80] = 0x40;
    bytes[0x81] = 0x7F;

    void *const container = bytes + 0x08;
    func_800D04EC(container, bytes + 0x1C);
    func_800D04EC(container, bytes + 0x48);
    func_800D04EC(container, bytes + 0x54);
    func_800D04EC(container, bytes + 0x60);
    func_800D04EC(container, bytes + 0x6C);
}
