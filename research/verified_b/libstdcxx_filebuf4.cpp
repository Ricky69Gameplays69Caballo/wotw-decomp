// GNU libstdc++ basic_filebuf<char> (layout as in libstdcxx_filebuf1.cpp, plus: codecvt max-per-char +0x124 and
// max_length +0x128, "encoding > 0" flag +0xE4, always_noconv flag +0xE5, conversion state +0x108):
// 0x800D4B5C set eof state and empty the get area (returns eof), 0x800D4D48 cache the codecvt facet of a locale.
#include <stdint.h>

#define SDAADDR(off) (0x802613A0u - (off))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*Fn)(uint32_t self);

extern "C" {
void func_800D4B0C(uint32_t self);                    // leave read mode
uint32_t func_800D41D4(uint32_t loc, uint32_t id);    // use_facet

static inline int32_t cvt_call(uint32_t cvt, uint32_t slot) {
    uint32_t vt = W(cvt + 0xC);
    return ((Fn)W(vt + slot + 4))(cvt + SH(vt + slot));
}

int32_t func_800D4B5C(uint32_t self) {   // hit eof: reset the get area
    func_800D4B0C(self);
    uint32_t g = W(self);
    B(self + 0xE8) = 0;
    B(self + 0xE9) = 1;
    W(g + 4) = 0;
    W(g + 0x10) = 0;
    W(g) = 0;
    W(g + 0x14) = 0;
    return -1;
}

void func_800D4D48(uint32_t self, uint32_t loc) {   // cache codecvt<char,char,mbstate_t> details
    uint32_t cvt = func_800D41D4(loc, SDAADDR(0x7A54));
    W(self + 0x120) = cvt;
    int32_t enc = cvt_call(cvt, 0x28);
    W(self + 0x124) = (uint32_t)(enc >= 1 ? enc : 1);
    W(self + 0x128) = (uint32_t)cvt_call(W(self + 0x120), 0x40);
    B(self + 0xE4) = enc > 0 ? 1 : 0;
    B(self + 0xE5) = (uint8_t)cvt_call(W(self + 0x120), 0x30);
}
}
