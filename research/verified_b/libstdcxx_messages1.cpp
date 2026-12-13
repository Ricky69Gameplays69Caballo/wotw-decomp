// GNU libstdc++ (GCC 2.95) messages-style facet and helpers (0x800E1738..0x800E1AE0): the constructor (facet base with
// refcount 1, vtable 0x80192420, implementation pointer +0x14 whose first word is cleared), the destructor (asks the
// implementation -- vtable at its +4 -- to release through slot +0x20 with 3 when it is active), three forwarders to
// the implementation's slots +0x08 / +0x10 / +0x18, a small object's constructor / deleting destructor (vtable
// 0x801923F0 at +4), the eof-returning default, and do_get returning a copy of the default string. The constructor's EH
// cleanup frames are stack-only and unlinked; only the normal path is expressed.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef void (*VFn)(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f);

extern "C" {
uint32_t func_80088140(void);                       // __get_eh_context
void func_800D3EFC(uint32_t self, uint32_t flags);  // facet destructor
void func_800C6FC8(uint32_t p);                     // operator delete
void func_800AD2C4(uint32_t str, uint32_t src);     // string copy ctor

uint32_t func_800E1738(uint32_t self, uint32_t impl) {
    func_80088140();
    W(self) = 1;
    W(self + 0xC) = 0x80191F68u;
    W(self + 8) = 0;
    W(self + 0xC) = 0x80192420u;
    W(self + 0x14) = impl;
    W(impl) = 0;
    return self;
}

void func_800E192C(uint32_t self, uint32_t flags) {
    W(self + 0xC) = 0x80192420u;
    uint32_t impl = W(self + 0x14);
    if (impl && W(impl)) {
        uint32_t vt = W(impl + 4);
        ((VFn)W(vt + 0x24))(impl + SH(vt + 0x20), 3, 0, 0, 0, 0);
    }
    func_800D3EFC(self, flags);
}

void func_800E19A4(uint32_t self, uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e) {
    uint32_t impl = W(self + 0x14);
    uint32_t vt = W(impl + 4);
    ((VFn)W(vt + 0xC))(impl + SH(vt + 8), a, b, c, d, e);
}

uint32_t func_800E19DC(uint32_t ret, uint32_t self, uint32_t b, uint32_t c, uint32_t d, uint32_t e) {
    uint32_t impl = W(self + 0x14);
    uint32_t vt = W(impl + 4);
    ((VFn)W(vt + 0x14))(ret, impl + SH(vt + 0x10), b, c, d, e);
    return ret;
}

void func_800E1A24(uint32_t self, uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e) {
    uint32_t impl = W(self + 0x14);
    uint32_t vt = W(impl + 4);
    ((VFn)W(vt + 0x1C))(impl + SH(vt + 0x18), a, b, c, d, e);
}

void func_800E1A5C(uint32_t self) {
    W(self + 4) = 0x801923F0u;
}

void func_800E1A70(uint32_t self, uint32_t flags) {
    W(self + 4) = 0x801923F0u;
    if (flags & 1)
        func_800C6FC8(self);
}

int32_t func_800E1AA4(void) {
    return -1;
}

uint32_t func_800E1AAC(uint32_t ret, uint32_t self, uint32_t cat, uint32_t set, uint32_t msg, uint32_t dfault) {
    func_800AD2C4(ret, dfault);
    return ret;
}
}
