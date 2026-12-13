// Compiler-generated (weak) front-end destructors and thunks that the linker placed after the runtime library
// (0x800E2C6C..0x800E2E7C): two leaf classes that only reset their vtable (0x801906D0 at +0xE4, 0x80190890 at +0x10)
// and optionally free themselves, one-call thunks to the FE_CLabel (0x8001080C) and FE base widget (0x80010620)
// destructors, and screen destructors that destroy two embedded labels / one embedded widget (flag 2 = member, no
// free) before the base destructor.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_800C6FC8(void *p);                 // operator delete
void func_8001080C(uint32_t obj, int flags); // FE_CLabel::~FE_CLabel
void func_80010620(uint32_t obj, int flags); // FE base widget destructor

void func_800E2C6C(uint8_t *self, int flags) {
    W((uint32_t)self + 0xE4) = 0x801906D0u;
    if (flags & 1)
        func_800C6FC8(self);
}

void func_800E2CA0(uint8_t *self, int flags) {
    W((uint32_t)self + 0x10) = 0x80190890u;
    if (flags & 1)
        func_800C6FC8(self);
}

void func_800E2CD4(uint32_t self, int flags) { func_8001080C(self, flags); }
void func_800E2CF4(uint32_t self, int flags) { func_80010620(self, flags); }

void func_800E2D14(uint32_t self, int flags) {
    func_8001080C(self + 0x100, 2);
    func_8001080C(self + 0x74, 2);
    func_80010620(self, flags);
}

void func_800E2D64(uint32_t self, int flags) { func_80010620(self, flags); }

void func_800E2D84(uint32_t self, int flags) {
    func_8001080C(self + 0x208, 2);
    func_8001080C(self + 0x17C, 2);
    func_80010620(self, flags);
}

void func_800E2DD4(uint32_t self, int flags) {
    func_80010620(self + 0x150, 2);
    func_80010620(self, flags);
}

void func_800E2E18(uint32_t self, int flags) {
    func_80010620(self + 0x308, 2);
    func_80010620(self, flags);
}

void func_800E2E5C(uint32_t self, int flags) { func_80010620(self, flags); }
}
