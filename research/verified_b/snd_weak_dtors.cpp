// Compiler-generated (weak) code for classes that own sound handles, placed after the runtime library:
// 0x800E481C is an inline CPlayer constructor part (clears the eight sound-handle pairs at +0x49C, +0x1284.., +0x8748..,
// constructs the effects object at +0x87BC with 0x80046CFC and clears the powerup sound +0xB35C); 0x800E48B8..
// 0x800E4C30 are destructors that stop each embedded sound handle (0x8007C2F0, in reverse declaration order), restore
// the common base vtable 0x801914F8 at +0 and free the object when flags & 1.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_80046CFC(uint32_t fx);
void func_8007C2F0(uint32_t handle);   // stop / release a sound handle
void func_800C6FC8(void *p);           // operator delete

uint32_t func_800E481C(uint32_t self) {
    static const uint16_t pairs[] = {0x49C, 0x1284, 0x128C, 0x1294};
    for (int i = 0; i < 4; i++) {
        W(self + pairs[i]) = 0;
        W(self + pairs[i] + 4) = 0;
    }
    for (int i = 0; i < 3; i++) {
        W(self + 0x8748 + i * 8) = 0;
        W(self + 0x874C + i * 8) = 0;
    }
    func_80046CFC(self + 0x87BC);
    W(self + 0xB35C) = 0;
    W(self + 0xB360) = 0;
    return self;
}

static inline void finish(uint32_t self, int flags) {
    W(self) = 0x801914F8u;
    if (flags & 1)
        func_800C6FC8((void *)self);
}

void func_800E48B8(uint32_t self, int flags) {
    func_8007C2F0(self + 0x3434);
    func_8007C2F0(self + 0x3294);
    finish(self, flags);
}
void func_800E4910(uint32_t self, int flags) { finish(self, flags); }
void func_800E4944(uint32_t self, int flags) { finish(self, flags); }
void func_800E4978(uint32_t self, int flags) { finish(self, flags); }
void func_800E49AC(uint32_t self, int flags) {
    func_8007C2F0(self + 0xC10);
    finish(self, flags);
}
void func_800E49FC(uint32_t self, int flags) {
    func_8007C2F0(self + 0xDC);
    finish(self, flags);
}
void func_800E4A4C(uint32_t self, int flags) { finish(self, flags); }
void func_800E4A80(uint32_t self, int flags) {
    func_8007C2F0(self + 0xC0);
    finish(self, flags);
}
void func_800E4AD0(uint32_t self, int flags) { finish(self, flags); }
void func_800E4B04(uint32_t self, int flags) {
    func_8007C2F0(self + 0x174);
    func_8007C2F0(self + 0x16C);
    finish(self, flags);
}
void func_800E4B5C(uint32_t self, int flags) {
    func_8007C2F0(self + 0xBCC);
    finish(self, flags);
}
void func_800E4BAC(uint32_t self, int flags) { finish(self, flags); }
void func_800E4BE0(uint32_t self, int flags) {
    func_8007C2F0(self + 0x1E84);
    finish(self, flags);
}
void func_800E4C30(uint32_t self, int flags) {
    func_8007C2F0(self + 0xBC);
    func_8007C2F0(self + 0xB4);
    func_8007C2F0(self + 0xAC);
    finish(self, flags);
}
}
