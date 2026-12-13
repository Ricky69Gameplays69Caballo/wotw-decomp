// GNU libstdc++ basic_filebuf<char> (layout as in libstdcxx_filebuf1.cpp / libstdcxx_filebuf4.cpp):
// 0x800D4BB4 refill: keep the unconverted tail, read more bytes, run codecvt::in into the external buffer and expose
// the result as the get area (no-conversion and partial-conversion cases), eof on failure;
// 0x800D4E18 basic_filebuf<char>::basic_filebuf(): streambuf base (vtable 0x80192018, get / put records at +8 / +0x68,
// locale at +0xC8), then the filebuf vtable 0x80191D28, the basic_file member, all buffer state cleared, and the
// codecvt details taken from a default locale. GCC 2.95 registers setjmp-style dynamic cleanup frames on the EH context
// chain (__get_eh_context()+4) around the member constructions and unlinks them before returning; those frames live
// in the stack frame and only matter when a constructor throws, so this source keeps the call (for the context
// lookup) and the normal-path effects, which leave the chain exactly as it was.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*InFn)(uint32_t self, uint32_t state, uint32_t from, uint32_t from_end, uint32_t *from_next,
                        uint32_t to, uint32_t to_end, uint32_t *to_next);

extern "C" {
uint32_t func_80088140(void);                                        // __get_eh_context
uint32_t func_800C9264(uint32_t dst, uint32_t src, uint32_t n);      // memmove
uint32_t func_800D45D0(uint32_t file, uint32_t buf, uint32_t n);     // basic_file read
int32_t func_800D4B5C(uint32_t self);                                // eof
uint32_t func_800D4028(uint32_t loc);                                // locale::locale()
void func_800D40D8(uint32_t loc, uint32_t flags);                    // locale::~locale
void func_800D4448(uint32_t file);                                   // basic_file ctor
void func_800D4D48(uint32_t self, uint32_t loc);                     // cache codecvt

int32_t func_800D4BB4(uint32_t self) {   // refill the get area
    uint32_t end = W(self + 0x100);
    uint32_t cur = W(self + 0xFC);
    W(self + 0x104) = W(self + 0x108);
    if (end > cur) {
        uint32_t n = end - cur;
        W(self + 0x100) = func_800C9264(W(self + 0xF4), cur, n) + n;
    } else {
        W(self + 0x100) = W(self + 0xF4);
    }
    for (;;) {
        int32_t got = (int32_t)func_800D45D0(self + 0xD4, W(self + 0x100), W(self + 0xF8) - W(self + 0x100));
        if (got <= 0)
            return -1;
        W(self + 0x100) += got;
        uint32_t cvt = W(self + 0x120);
        uint32_t vt = W(cvt + 0xC);
        uint32_t from_next, to_next;
        int32_t r = ((InFn)W(vt + 0x1C))(cvt + SH(vt + 0x18), self + 0x108, W(self + 0xF4), W(self + 0x100),
                                          &from_next, W(self + 0xEC), W(self + 0xF0), &to_next);
        if (r == 3) {
            uint32_t e = W(self + 0x100);
            uint32_t ib = W(self + 0xF4);
            uint32_t g = W(self);
            W(self + 0xFC) = e;
            W(g + 4) = e - ib;
            W(g + 0x10) = ib;
            W(g) = ib;
            W(g + 0x14) = e - ib;
            return B(W(self + 0xF4));
        }
        if (r == 2)
            break;
        uint32_t tn = to_next, ext = W(self + 0xEC), ib = W(self + 0xF4), fn = from_next;
        if (tn != ext && fn == ib)
            break;
        if (B(self + 0xE4) && (int32_t)((tn - ext) * W(self + 0x124)) != (int32_t)(fn - ib))
            break;
        if (tn != ext) {
            uint32_t g = W(self);
            W(self + 0xFC) = fn;
            W(g + 4) = tn - ext;
            W(g + 0x10) = ext;
            W(g) = ext;
            W(g + 0x14) = tn - ext;
            return B(W(self + 0xEC));
        }
        if ((int32_t)(fn - ib) >= (int32_t)W(self + 0x128))
            break;
    }
    return func_800D4B5C(self);
}

void func_800D4E18(uint32_t self) {   // basic_filebuf<char>::basic_filebuf()
    func_80088140();
    W(self + 0xD0) = 0x80192018u;
    W(self) = self + 8;
    W(self + 4) = self + 0x68;
    func_800D4028(self + 0xC8);
    uint32_t g = W(self);
    W(g + 4) = 0;
    W(g + 0x10) = 0;
    W(g) = 0;
    W(g + 0x14) = 0;
    uint32_t p = W(self + 4);
    W(p + 8) = 0;
    W(p + 0x10) = 0;
    W(p) = 0;
    W(p + 0x14) = 0;
    W(self + 0xD0) = 0x80191D28u;
    func_800D4448(self + 0xD4);
    B(self + 0xEA) = 0;
    W(self + 0x120) = 0;
    W(self + 0x128) = 1;
    B(self + 0xE4) = 0;
    B(self + 0xE5) = 0;
    B(self + 0xE6) = 0;
    B(self + 0xE7) = 0;
    B(self + 0xE8) = 0;
    B(self + 0xE9) = 0;
    for (uint32_t off = 0xEC; off <= 0x11C; off += 4)
        W(self + off) = 0;
    W(self + 0x124) = 1;
    uint32_t loc[1];
    func_800D4028((uint32_t)loc);
    func_800D4D48(self, (uint32_t)loc);
    func_800D40D8((uint32_t)loc, 2);
}
}
