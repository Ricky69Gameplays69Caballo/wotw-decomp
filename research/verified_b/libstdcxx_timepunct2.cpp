// libstdc++ (GCC 2.95) __timepunct<char> deleting destructor (0x800ED9E4): release the five single strings at +0x2C0 /
// +0x2B0 / +0x2A0 / +0x290 / +0x280, then the string arrays back to front -- am/pm [+0x260, +0x280), month names
// [+0xE0, +0x260), day names [+0, +0xE0) -- each string's storage going to operator delete above 0x80 bytes or to the
// node allocator; with flag 1 the object itself is deleted. The constructor (0x800EDBD0) default-constructs all of
// them (0x800AD8E0) in member order -- 14 day names, 24 month names, 2 am/pm strings, then the five singles -- inside
// stack-only setjmp EH frames, and returns the object.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_800C6FC8(uint32_t p);
void func_800ACF24(uint32_t p, uint32_t n);
uint32_t func_80088140(void);
void func_800AD8E0(uint32_t s);

static inline void release(uint32_t s) {
    uint32_t p = W(s);
    uint32_t n = W(s + 0xC) - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
}

static inline void destroy_back(uint32_t lo, uint32_t hi) {
    while (hi != lo) {
        hi -= 16;
        release(hi);
    }
}

void func_800ED9E4(uint32_t self, uint32_t flags) {
    release(self + 0x2C0);
    release(self + 0x2B0);
    release(self + 0x2A0);
    release(self + 0x290);
    release(self + 0x280);
    if (self + 0x260 != 0)
        destroy_back(self + 0x260, self + 0x280);
    if (self + 0xE0 != 0)
        destroy_back(self + 0xE0, self + 0x260);
    if (self != 0)
        destroy_back(self, self + 0xE0);
    if (flags & 1)
        func_800C6FC8(self);
}

uint32_t func_800EDBD0(uint32_t self) {
    func_80088140();
    uint32_t p = self;
    for (int i = 0; i < 14; i++, p += 16)
        func_800AD8E0(p);
    p = self + 0xE0;
    for (int i = 0; i < 24; i++, p += 16)
        func_800AD8E0(p);
    p = self + 0x260;
    for (int i = 0; i < 2; i++, p += 16)
        func_800AD8E0(p);
    func_800AD8E0(self + 0x280);
    func_800AD8E0(self + 0x290);
    func_800AD8E0(self + 0x2A0);
    func_800AD8E0(self + 0x2B0);
    func_800AD8E0(self + 0x2C0);
    return self;
}
}
