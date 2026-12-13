// Compiler-generated (weak) front-end screen destructors placed after the runtime library (0x800E34E0..0x800E44FC,
// straight-line ones): each destroys its member widgets in reverse declaration order with flag 2 (member: destroy,
// do not free) -- labels 0x8001080C, bitmaps / base widgets 0x80010620, buttons 0x800106D0 -- and finishes with the
// FE screen base destructor 0x80013FC4(self, flags), which also frees the object when flags request it. The bodies
// were transcribed mechanically from the call sequences (scratch gen_dtors.py) and then verified like any other.
#include <stdint.h>

extern "C" {
void func_8001080C(uint32_t obj, int flags);   // FE_CLabel::~FE_CLabel
void func_80010620(uint32_t obj, int flags);   // FE widget / bitmap destructor
void func_800106D0(uint32_t obj, int flags);   // FE button destructor
void func_80013FC4(uint32_t obj, int flags);   // FE screen base destructor
void func_800E34E0(uint32_t self, int flags) {
    func_8001080C(self + 0x240, 2);
    func_8001080C(self + 0x1B4, 2);
    func_80010620(self + 0x140, 2);
    func_8001080C(self + 0xB0, 2);
    func_8001080C(self + 0x20, 2);
    func_80013FC4(self, flags);
}

void func_800E3558(uint32_t self, int flags) {
    func_80013FC4(self, flags);
}

void func_800E3578(uint32_t self, int flags) {
    func_8001080C(self + 0x120, 2);
    func_8001080C(self + 0x94, 2);
    func_80010620(self + 0x20, 2);
    func_80013FC4(self, flags);
}

void func_800E35D8(uint32_t self, int flags) {
    func_8001080C(self + 0x510, 2);
    func_8001080C(self + 0x484, 2);
    func_80010620(self + 0x410, 2);
    func_8001080C(self + 0x380, 2);
    func_8001080C(self + 0x2F0, 2);
    func_8001080C(self + 0x260, 2);
    func_8001080C(self + 0x1D0, 2);
    func_8001080C(self + 0x140, 2);
    func_8001080C(self + 0xB0, 2);
    func_8001080C(self + 0x20, 2);
    func_80013FC4(self, flags);
}

void func_800E368C(uint32_t self, int flags) {
    func_80010620(self + 0x57C, 2);
    func_8001080C(self + 0x4F0, 2);
    func_8001080C(self + 0x464, 2);
    func_80010620(self + 0x3F0, 2);
    func_800106D0(self + 0x350, 2);
    func_800106D0(self + 0x2B0, 2);
    func_800106D0(self + 0x210, 2);
    func_800106D0(self + 0x170, 2);
    func_800106D0(self + 0xD0, 2);
    func_800106D0(self + 0x30, 2);
    func_80013FC4(self, flags);
}

void func_800E3740(uint32_t self, int flags) {
    func_8001080C(self + 0x13C, 2);
    func_8001080C(self + 0xB0, 2);
    func_8001080C(self + 0x24, 2);
    func_80013FC4(self, flags);
}

void func_800E379C(uint32_t self, int flags) {
    func_8001080C(self + 0x360, 2);
    func_8001080C(self + 0x2D4, 2);
    func_80010620(self + 0x260, 2);
    func_80010620(self + 0xAC, 2);
    func_8001080C(self + 0x20, 2);
    func_80013FC4(self, flags);
}

void func_800E3814(uint32_t self, int flags) {
    func_8001080C(self + 0x4A8, 2);
    func_8001080C(self + 0x418, 2);
    func_8001080C(self + 0x388, 2);
    func_8001080C(self + 0x2F8, 2);
    func_8001080C(self + 0x268, 2);
    func_8001080C(self + 0x1D8, 2);
    func_8001080C(self + 0x14C, 2);
    func_8001080C(self + 0xC0, 2);
    func_8001080C(self + 0x34, 2);
    func_80013FC4(self, flags);
}

void func_800E38B8(uint32_t self, int flags) {
    func_8001080C(self + 0x528, 2);
    func_8001080C(self + 0x498, 2);
    func_8001080C(self + 0x408, 2);
    func_8001080C(self + 0x378, 2);
    func_8001080C(self + 0x2E8, 2);
    func_8001080C(self + 0x258, 2);
    func_8001080C(self + 0x1C8, 2);
    func_8001080C(self + 0x13C, 2);
    func_8001080C(self + 0xB0, 2);
    func_8001080C(self + 0x24, 2);
    func_80013FC4(self, flags);
}

void func_800E3968(uint32_t self, int flags) {
    func_8001080C(self + 0x4A8, 2);
    func_8001080C(self + 0x418, 2);
    func_8001080C(self + 0x388, 2);
    func_8001080C(self + 0x2F8, 2);
    func_8001080C(self + 0x268, 2);
    func_8001080C(self + 0x1D8, 2);
    func_8001080C(self + 0x14C, 2);
    func_8001080C(self + 0xC0, 2);
    func_8001080C(self + 0x34, 2);
    func_80013FC4(self, flags);
}

void func_800E3DA4(uint32_t self, int flags) {
    func_8001080C(self + 0x62C, 2);
    func_8001080C(self + 0x5A0, 2);
    func_80010620(self + 0x52C, 2);
    func_8001080C(self + 0x49C, 2);
    func_8001080C(self + 0x40C, 2);
    func_8001080C(self + 0x37C, 2);
    func_8001080C(self + 0x2EC, 2);
    func_8001080C(self + 0x25C, 2);
    func_8001080C(self + 0x1CC, 2);
    func_8001080C(self + 0x13C, 2);
    func_8001080C(self + 0xAC, 2);
    func_8001080C(self + 0x20, 2);
    func_80013FC4(self, flags);
}

void func_800E3E70(uint32_t self, int flags) {
    func_8001080C(self + 0x50C, 2);
    func_8001080C(self + 0x480, 2);
    func_80010620(self + 0x40C, 2);
    func_8001080C(self + 0x37C, 2);
    func_8001080C(self + 0x2EC, 2);
    func_8001080C(self + 0x25C, 2);
    func_8001080C(self + 0x1CC, 2);
    func_8001080C(self + 0x13C, 2);
    func_8001080C(self + 0xAC, 2);
    func_8001080C(self + 0x20, 2);
    func_80013FC4(self, flags);
}

void func_800E3F24(uint32_t self, int flags) {
    func_8001080C(self + 0x35C, 2);
    func_8001080C(self + 0x2D0, 2);
    func_80010620(self + 0x25C, 2);
    func_8001080C(self + 0x1CC, 2);
    func_8001080C(self + 0x13C, 2);
    func_8001080C(self + 0xAC, 2);
    func_8001080C(self + 0x20, 2);
    func_80013FC4(self, flags);
}

void func_800E3FB4(uint32_t self, int flags) {
    func_8001080C(self + 0x2CC, 2);
    func_8001080C(self + 0x240, 2);
    func_80010620(self + 0x1CC, 2);
    func_8001080C(self + 0x13C, 2);
    func_8001080C(self + 0xAC, 2);
    func_8001080C(self + 0x20, 2);
    func_80013FC4(self, flags);
}

void func_800E4038(uint32_t self, int flags) {
    func_8001080C(self + 0xA10, 2);
    func_8001080C(self + 0x984, 2);
    func_80010620(self + 0x910, 2);
    func_80010620(self + 0x328, 2);
    func_80010620(self + 0x20, 2);
    func_80013FC4(self, flags);
}

void func_800E4434(uint32_t self, int flags) {
    func_8001080C(self + 0x20, 2);
    func_80013FC4(self, flags);
}

void func_800E4478(uint32_t self, int flags) {
    func_8001080C(self + 0x2CC, 2);
    func_8001080C(self + 0x240, 2);
    func_80010620(self + 0x1CC, 2);
    func_8001080C(self + 0x140, 2);
    func_8001080C(self + 0xB0, 2);
    func_8001080C(self + 0x20, 2);
    func_80013FC4(self, flags);
}
}

