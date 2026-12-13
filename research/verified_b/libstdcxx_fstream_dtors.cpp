// GNU libstdc++ (GCC 2.95) basic_fstream / basic_ifstream / basic_ofstream<char> destructors (0x800D62EC,
// 0x800D6420, 0x800D64FC). The object's first word points at its virtual base (basic_ios), whose vtable slot +0x54 is
// re-pointed while each layer is torn down. When the complete-object flag is clear, GCC 2.95 copies the 0x18-byte
// thunk table to the stack and patches its this-adjustment (+8) for the current subobject before handing it to the
// virtual base; that stack copy is what ends up in vbase+0x54 (it is reproduced here, the harness masks stack
// addresses). Then: destroy the basic_filebuf member, run the istream / ostream part, destroy the virtual base ios
// (0x800D6ACC) when flags & 2, and free when flags & 1.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))

extern "C" {
void func_800D568C(uint32_t self, uint32_t flags);   // basic_filebuf<char>::~basic_filebuf
void func_800D6ACC(uint32_t self, uint32_t flags);   // basic_ios<char>::~basic_ios
void func_800E5960(uint32_t self, uint32_t flags);   // basic_istream<char>::~basic_istream
void func_800EE8A0(uint32_t self, uint32_t flags);   // basic_ostream<char>::~basic_ostream
void func_800C6FC8(uint32_t p);                      // operator delete

static inline void install_copy(uint32_t self, volatile uint32_t *tmp, uint32_t table, uint32_t delta) {
    for (int i = 0; i < 6; i++)
        tmp[i] = W(table + 4 * i);
    W(W(self) + 0x54) = (uint32_t)tmp;
    *(volatile uint16_t *)((uint32_t)tmp + 8) = (uint16_t)(H(table + 8) + (self - (W(self) - delta)));
}

static inline void finish(uint32_t self, uint32_t flags) {
    if (flags & 2) {
        uint32_t vb = W(self);
        W(vb + 0x54) = 0x80191DA8u;
        func_800D6ACC(vb, 0);
    }
    if (flags & 1)
        func_800C6FC8(self);
}

void func_800D62EC(uint32_t self, uint32_t flags) {   // basic_fstream<char>::~basic_fstream
    volatile uint32_t tmp1[6], tmp2[6];
    W(W(self) + 0x54) = 0x80191FC8u;
    if (flags == 0)
        install_copy(self, tmp1, 0x80191FC8u, 0x13C);
    func_800D568C(self + 8, 2);
    W(W(self) + 0x54) = 0x80191D10u;
    install_copy(self, tmp2, 0x80191D10u, 8);
    finish(self, flags);
}

void func_800D6420(uint32_t self, uint32_t flags) {   // basic_ifstream<char>::~basic_ifstream
    volatile uint32_t tmp[6];
    W(W(self) + 0x54) = 0x80191FB0u;
    if (flags == 0)
        install_copy(self, tmp, 0x80191FB0u, 0x138);
    func_800D568C(self + 4, 2);
    func_800E5960(self, 0);
    finish(self, flags);
}

void func_800D64FC(uint32_t self, uint32_t flags) {   // basic_ofstream<char>::~basic_ofstream
    volatile uint32_t tmp[6];
    W(W(self) + 0x54) = 0x80191F80u;
    if (flags == 0)
        install_copy(self, tmp, 0x80191F80u, 0x140);
    func_800D568C(self + 0xC, 2);
    func_800EE8A0(self, 0);
    finish(self, flags);
}
}
