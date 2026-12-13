// libstdc++ (GCC 2.95) basic_ostream<char> constructor (0x800E56B8: with in_charge it builds the ios virtual base at
// +4 (0x800D7048) and points the base pointer at it; installs vtable 0x80191CF8 in the ios (+0x54) -- or, when not in
// charge, a stack copy of its first six words whose this-adjustment halfword (+8) is offset by the base distance, as
// GCC 2.95 does for virtual bases -- then basic_ios::init(sb) (0x800D6F38)), the ostream / istream destructors
// (0x800E5960 / 0x800E5A24: same vtable handling with 0x80191CF8 / 0x80191D10 and base offsets 4 / 8, then with flag 2
// the ios destructor (vtable 0x80191DA8, 0x800D6ACC), with flag 1 operator delete) and a holder destructor (0x800E5AE8:
// operator delete[] (0x800C6FF0) on the held pointer). The setjmp EH frame is stack-only.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80088140(void);                         // __get_eh_context
void func_800D7048(uint32_t ios);                     // basic_ios constructor
void func_800D6F38(uint32_t ios, uint32_t sb);        // basic_ios::init
void func_800D6ACC(uint32_t ios, uint32_t flags);     // basic_ios destructor
void func_800C6FC8(uint32_t p);                       // operator delete
void func_800C6FF0(uint32_t p);                       // operator delete[]

static inline void vt_copy(uint32_t self, uint32_t vt, volatile uint32_t *tmp, uint32_t base_off) {
    for (int i = 0; i < 6; i++)
        tmp[i] = W(vt + i * 4);
    W(W(self) + 0x54) = (uint32_t)tmp;
    uint16_t adj = H(vt + 8);
    *(volatile uint16_t *)&tmp[2] = (uint16_t)(adj + (self - (W(self) - base_off)));
}

uint32_t func_800E56B8(uint32_t self, int in_charge, uint32_t sb) {
    func_80088140();
    if (in_charge) {
        W(self) = self + 4;
        func_800D7048(self + 4);
    }
    volatile uint32_t tmp[6];
    W(W(self) + 0x54) = 0x80191CF8u;
    if (!in_charge)
        vt_copy(self, 0x80191CF8u, tmp, 4);
    func_800D6F38(W(self), sb);
    return self;
}

static inline void stream_dtor(uint32_t self, uint32_t flags, uint32_t vt, uint32_t base_off) {
    volatile uint32_t tmp[6];
    W(W(self) + 0x54) = vt;
    if (flags == 0)
        vt_copy(self, vt, tmp, base_off);
    if (flags & 2) {
        W(W(self) + 0x54) = 0x80191DA8u;
        func_800D6ACC(W(self), 0);
    }
    if (flags & 1)
        func_800C6FC8(self);
}

void func_800E5960(uint32_t self, uint32_t flags) {
    stream_dtor(self, flags, 0x80191CF8u, 4);
}

void func_800E5A24(uint32_t self, uint32_t flags) {
    stream_dtor(self, flags, 0x80191D10u, 8);
}

void func_800E5AE8(uint32_t self, uint32_t flags) {
    if (W(self))
        func_800C6FF0(W(self));
    if (flags & 1)
        func_800C6FC8(self);
}
}
