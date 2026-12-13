// GNU libstdc++ (GCC 2.95) basic_ios<char> / basic_streambuf<char>: 0x800D6F38 basic_ios::init(sb) (attach the
// streambuf, imbue a default locale, then the documented defaults: badbit if no streambuf, fill ' ', flags
// skipws|dec 0x1008, width 0, precision 6, tie 0, exception mask 0), 0x800D7048 basic_ios constructor (ios_base base,
// vtable slot +0x54 = 0x80191DA8, fill / rdbuf / tie cleared), 0x800D722C basic_ios destructor, 0x800D725C
// basic_streambuf destructor (vtable 0x80192018, locale +0xC8). EH cleanup frames are stack-only and unlinked before
// returning; only the normal path is expressed.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80088140(void);                                     // __get_eh_context
uint32_t func_800D6B68(uint32_t self, uint32_t sb);               // rdbuf(sb)
uint32_t func_800D4028(uint32_t self);                            // locale::locale()
uint32_t func_800D6BB4(uint32_t ret, uint32_t self, uint32_t loc);   // basic_ios::imbue
void func_800D40D8(uint32_t self, uint32_t flags);                // locale::~locale
uint32_t func_800D67B0(uint32_t self);                            // ios_base ctor
void func_800D6ACC(uint32_t self, uint32_t flags);                // ios_base dtor
void func_800C6FC8(uint32_t p);                                   // operator delete

void func_800D6F38(uint32_t self, uint32_t sb) {   // basic_ios<char>::init
    func_80088140();
    func_800D6B68(self, sb);
    uint32_t loc[1], old[1];
    func_800D4028((uint32_t)loc);
    func_800D6BB4((uint32_t)old, self, (uint32_t)loc);
    func_800D40D8((uint32_t)old, 2);
    func_800D40D8((uint32_t)loc, 2);
    W(self + 4) = sb == 0;
    B(self + 0x58) = 0x20;
    W(self) = 0x1008;
    W(self + 0x18) = 0;
    W(self + 0x14) = 6;
    W(self + 0x60) = 0;
    W(self + 0x10) = 0;
}

uint32_t func_800D7048(uint32_t self) {   // basic_ios<char>::basic_ios
    func_80088140();
    func_800D67B0(self);
    W(self + 0x54) = 0x80191DA8u;
    B(self + 0x58) = 0;
    W(self + 0x60) = 0;
    W(self + 0x5C) = 0;
    return self;
}

void func_800D722C(uint32_t self, uint32_t flags) {   // basic_ios<char>::~basic_ios
    W(self + 0x54) = 0x80191DA8u;
    func_800D6ACC(self, flags);
}

void func_800D725C(uint32_t self, uint32_t flags) {   // basic_streambuf<char>::~basic_streambuf
    W(self + 0xD0) = 0x80192018u;
    func_800D40D8(self + 0xC8, 2);
    if (flags & 1)
        func_800C6FC8(self);
}
}
