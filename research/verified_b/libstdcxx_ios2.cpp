// GNU libstdc++ (GCC 2.95) ios_base: 0x800D6660 imbue (returns the previous locale through the hidden result pointer,
// fires the imbue callbacks), 0x800D67B0 the constructor (zeroed state words, vtable slot +0x54 = 0x80191FE0, locale
// at +0x1C, callback / word arrays +0x20..+0x40, a node-allocated vector at +0x44), 0x800D6ACC the destructor
// (erase callbacks, free the arrays, release the vector and the locale), 0x800D6B68 rdbuf(sb) (badbit when sb is null,
// reporting when that bit is enabled in the exception mask +0x10). GCC 2.95 links setjmp-style cleanup frames into
// the EH context chain (__get_eh_context()+4) around these member constructions and removes them before returning;
// only the normal-path effects are expressed.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80088140(void);                              // __get_eh_context
uint32_t func_800D4084(uint32_t self, uint32_t other);     // locale copy ctor
uint32_t func_800D4130(uint32_t self, uint32_t other);     // locale::operator=
void func_800D40D8(uint32_t self, uint32_t flags);         // locale::~locale
uint32_t func_800D4028(uint32_t self);                     // locale::locale()
void func_800D6718(uint32_t self, uint32_t event);         // _M_call_callbacks
void func_800AD8E0(uint32_t vec);                          // vector initialisation
void func_800C9198(uint32_t p);                            // free
void func_800C6FC8(uint32_t p);                            // operator delete
void func_800ACF24(uint32_t p, uint32_t n);                // node allocator deallocate
void func_800D6780(void);                                  // failure report

uint32_t func_800D6660(uint32_t ret, uint32_t self, uint32_t loc) {   // ios_base::imbue
    func_80088140();
    uint32_t old[1];
    func_800D4084((uint32_t)old, self + 0x1C);
    func_800D4130(self + 0x1C, loc);
    func_800D6718(self, 1);
    func_800D4084(ret, (uint32_t)old);
    func_800D40D8((uint32_t)old, 2);
    return ret;
}

uint32_t func_800D67B0(uint32_t self) {   // ios_base::ios_base
    func_80088140();
    for (uint32_t off = 0; off <= 0x18; off += 4)
        W(self + off) = 0;
    W(self + 0x54) = 0x80191FE0u;
    func_800D4028(self + 0x1C);
    for (uint32_t off = 0x20; off <= 0x40; off += 4)
        W(self + off) = 0;
    func_800AD8E0(self + 0x44);
    return self;
}

void func_800D6ACC(uint32_t self, uint32_t flags) {   // ios_base::~ios_base
    W(self + 0x54) = 0x80191FE0u;
    func_800D6718(self, 0);
    func_800C9198(W(self + 0x20));
    func_800C9198(W(self + 0x2C));
    func_800C9198(W(self + 0x34));
    uint32_t p = W(self + 0x44);
    uint32_t n = W(self + 0x50) - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
    func_800D40D8(self + 0x1C, 2);
    if (flags & 1)
        func_800C6FC8(self);
}

uint32_t func_800D6B68(uint32_t self, uint32_t sb) {   // basic_ios::rdbuf(sb)
    uint32_t bad = sb == 0;
    uint32_t old = W(self + 0x5C);
    uint32_t mask = W(self + 0x10);
    W(self + 0x5C) = sb;
    W(self + 4) = bad;
    if (bad & mask)
        func_800D6780();
    return old;
}
}
