// GNU libstdc++ (GCC 2.95) num_put<char> do_put overloads (0x800DD804..0x800DDE20). ostreambuf_iterator by value
// {streambuf* +0, ok +4}; ios flags +0, width +0x18, ctype cache +0x3C, numpunct cache +0x40, locale +0x1C.
// Integers are formatted backwards into a 0x40-byte stack buffer that ends where the iterator copy lives
// (0x800E6CAC long / 0x800E7920 unsigned long / 0x800E8538 long long / 0x800E86EC unsigned long long) and written with
// padding / grouping by 0x800E77E8; floating point forwards to 0x800E83B8 / 0x800E8478 (value stays in f1); bool uses
// the integer path unless boolalpha, otherwise writes numpunct truename / falsename through 0x800E6E8C with internal
// adjustment mapped to right and width consumed; void* prints as hex with showbase through the long long overload
// (width forced to 10, flags restored afterwards). Plus a forwarder and a facet destructor. EH cleanup frames are
// stack-only and unlinked; only normal-path effects are expressed.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn1)(uint32_t self, int32_t a);
typedef void (*RetFn)(uint32_t ret, uint32_t self);
typedef void (*PutFn)(uint32_t ret, uint32_t self, uint32_t s, uint32_t ios, uint32_t fill, uint32_t v);
typedef void (*PutLLFn)(uint32_t ret, uint32_t self, uint32_t s, uint32_t ios, int32_t fill, uint32_t x,
                        int64_t v);

extern "C" {
uint32_t func_80088140(void);                                       // __get_eh_context
uint32_t func_800D4084(uint32_t self, uint32_t other);              // locale copy ctor
void func_800D40D8(uint32_t self, uint32_t flags);                  // locale::~locale
void func_800C6FC8(uint32_t p);                                     // operator delete
void func_800ACF24(uint32_t p, uint32_t n);                         // node allocator deallocate
void func_800D3EFC(uint32_t self, uint32_t flags);                  // facet destructor
void func_800EE9D4(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f, uint32_t g, uint32_t h);
uint32_t func_800E6CAC(uint32_t end, uint32_t flags, int32_t v);
uint32_t func_800E7920(uint32_t end, uint32_t flags, uint32_t v);
uint32_t func_800E8538(uint32_t end, uint32_t flags, int64_t v);
uint32_t func_800E86EC(uint32_t end, uint32_t flags, uint64_t v);
void func_800E77E8(uint32_t ret, uint32_t lo, uint32_t hi, uint32_t s, uint32_t ios, uint32_t flags, uint32_t fill);
void func_800E83B8(uint32_t ret, uint32_t s, uint32_t ios, uint32_t fill);
void func_800E8478(uint32_t ret, uint32_t s, uint32_t ios, uint32_t fill);
void func_800E6E8C(uint32_t ret, uint32_t str, uint32_t n, uint32_t s, uint32_t flags, uint32_t width, uint32_t fill,
                   uint32_t a, uint32_t b);

struct Buf {
    uint8_t digits[0x40];
    volatile uint32_t s[2];
};

void func_800DD804(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f, uint32_t g, uint32_t h) {
    func_800EE9D4(a, b, c, d, e, f, g, h);
}

uint32_t func_800DD824(uint32_t ret, uint32_t self, uint32_t sp, uint32_t ios, uint32_t fill, int32_t v) {
    Buf b;
    uint32_t flags = W(ios);
    uint32_t s0 = W(sp), s1 = W(sp + 4);
    uint32_t p = func_800E6CAC((uint32_t)b.s, flags, v);
    b.s[0] = s0;
    b.s[1] = s1;
    func_800E77E8(ret, p, (uint32_t)b.s, (uint32_t)b.s, ios, flags, fill);
    return ret;
}

uint32_t func_800DDA8C(uint32_t ret, uint32_t self, uint32_t sp, uint32_t ios, uint32_t fill, uint32_t v) {
    Buf b;
    uint32_t flags = W(ios);
    uint32_t s0 = W(sp), s1 = W(sp + 4);
    uint32_t p = func_800E7920((uint32_t)b.s, flags, v);
    b.s[0] = s0;
    b.s[1] = s1;
    func_800E77E8(ret, p, (uint32_t)b.s, (uint32_t)b.s, ios, flags, fill);
    return ret;
}

uint32_t func_800DDB0C(uint32_t ret, uint32_t self, uint32_t sp, uint32_t ios, uint32_t fill, uint32_t pad,
                       int64_t v) {
    Buf b;
    uint32_t flags = W(ios);
    uint32_t s0 = W(sp), s1 = W(sp + 4);
    uint32_t p = func_800E8538((uint32_t)b.s, flags, v);
    b.s[0] = s0;
    b.s[1] = s1;
    func_800E77E8(ret, p, (uint32_t)b.s, (uint32_t)b.s, ios, flags, fill);
    return ret;
}

uint32_t func_800DDB90(uint32_t ret, uint32_t self, uint32_t sp, uint32_t ios, uint32_t fill, uint32_t pad,
                       uint64_t v) {
    Buf b;
    uint32_t flags = W(ios);
    uint32_t s0 = W(sp), s1 = W(sp + 4);
    uint32_t p = func_800E86EC((uint32_t)b.s, flags, v);
    b.s[0] = s0;
    b.s[1] = s1;
    func_800E77E8(ret, p, (uint32_t)b.s, (uint32_t)b.s, ios, flags, fill);
    return ret;
}

uint32_t func_800DDC14(uint32_t ret, uint32_t self, uint32_t sp, uint32_t ios, uint32_t fill) {   // double (f1)
    volatile uint32_t s[2];
    s[0] = W(sp);
    s[1] = W(sp + 4);
    func_800E83B8(ret, (uint32_t)s, ios, fill);
    return ret;
}

uint32_t func_800DDC64(uint32_t ret, uint32_t self, uint32_t sp, uint32_t ios, uint32_t fill) {   // long double (f1)
    volatile uint32_t s[2];
    s[0] = W(sp);
    s[1] = W(sp + 4);
    func_800E8478(ret, (uint32_t)s, ios, fill);
    return ret;
}

uint32_t func_800DD8A4(uint32_t ret, uint32_t self, uint32_t sp, uint32_t ios, uint32_t fill, uint32_t v) {   // bool
    uint32_t s0 = W(sp), s1 = W(sp + 4);
    func_80088140();
    volatile uint32_t s[2];
    if (!(W(ios) & 0x100)) {
        s[0] = s0;
        s[1] = s1;
        uint32_t vt = W(self + 0xC);
        ((PutFn)W(vt + 0x1C))(ret, self + SH(vt + 0x18), (uint32_t)s, ios, fill, v);
        return ret;
    }
    uint32_t loc[1];
    func_800D4084((uint32_t)loc, ios + 0x1C);
    uint32_t np = W(ios + 0x40);
    volatile uint32_t name[4];
    uint32_t vt = W(np + 0xC);
    if (v)
        ((RetFn)W(vt + 0x2C))((uint32_t)name, np + SH(vt + 0x28));
    else
        ((RetFn)W(vt + 0x34))((uint32_t)name, np + SH(vt + 0x30));
    uint32_t flags = W(ios);
    if ((flags & 7) == 4)
        flags = (flags & ~7u) | 2;
    uint32_t width = W(ios + 0x18);
    s[0] = s0;
    s[1] = s1;
    W(ios + 0x18) = 0;
    func_800E6E8C(ret, name[0], name[1] - name[0], (uint32_t)s, flags, width, fill, 0, 0);
    uint32_t p = name[0], n = name[3] - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
    func_800D40D8((uint32_t)loc, 2);
    return ret;
}

uint32_t func_800DDCB4(uint32_t ret, uint32_t self, uint32_t sp, uint32_t ios, uint32_t fill, uint32_t v) {   // void*
    uint32_t s0 = W(sp), s1 = W(sp + 4);
    func_80088140();
    uint32_t loc[1];
    func_800D4084((uint32_t)loc, ios + 0x1C);
    W(ios + 0x18) = 10;
    uint32_t old = W(ios);
    volatile uint32_t s[2], res[2];
    s[0] = s0;
    s[1] = s1;
    W(ios) = ((((old & ~0x38u) | 0x210) & ~7u) | 4);
    uint32_t ct = W(ios + 0x3C);
    uint32_t vt = W(self + 0xC);
    uint32_t obj = self + SH(vt + 0x40);
    uint32_t cvt = W(ct + 0xC);
    int32_t zero = (int8_t)((VFn1)W(cvt + 0x34))(ct + SH(cvt + 0x30), '0');
    ((PutLLFn)W(vt + 0x44))((uint32_t)res, obj, (uint32_t)s, ios, zero, v, (int64_t)(int32_t)v);
    W(ios) = old;
    W(ret) = res[0];
    W(ret + 4) = res[1];
    func_800D40D8((uint32_t)loc, 2);
    return ret;
}

void func_800DDDF0(uint32_t self, uint32_t flags) {
    W(self + 0xC) = 0x80191E28u;
    func_800D3EFC(self, flags);
}
}
