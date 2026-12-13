// GNU libstdc++ basic_filebuf<char> (layout as in libstdcxx_filebuf6.cpp): 0x800D59B8 prepare for a seek (flush the
// put area through the virtual overflow(eof), optionally unshift, restore a pending pushback get area),
// 0x800D6208 sync, 0x800D6268 imbue, and 0x800D62A0 the fstream unit's static init / destruction of its
// ios_base::Init object (SDA -0x7490).
#include <stdint.h>

#define SDAADDR(off) (0x802613A0u - (off))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*OvfFn)(uint32_t self, int32_t c);

extern "C" {
int func_800D547C(uint32_t self);                     // unshift
void func_800D4D48(uint32_t self, uint32_t loc);      // cache codecvt
uint32_t func_800D3F30(uint32_t self);                // ios_base::Init::Init
void func_800D3F74(uint32_t self, uint32_t flags);    // ios_base::Init::~Init

static inline int32_t overflow_eof(uint32_t self) {
    uint32_t vt = W(self + 0xD0);
    return ((OvfFn)W(vt + 0x6C))(self + SH(vt + 0x68), -1);
}

int func_800D59B8(uint32_t self, int unshift) {   // flush before seeking
    uint8_t writing = B(self + 0xE8);
    B(self + 0xE9) = 0;
    if (writing) {
        int ok = overflow_eof(self) != -1;
        if (unshift) {
            int r = 0;
            if (ok && func_800D547C(self))
                r = 1;
            ok = r;
        }
        if (!ok) {
            uint32_t p = W(self + 4);
            B(self + 0xE9) = 1;
            B(self + 0xE8) = 0;
            W(p + 8) = 0;
            W(p + 0x10) = 0;
            W(p) = 0;
            W(p + 0x14) = 0;
            return 0;
        }
    }
    if (B(self + 0xE7) && B(self + 0xEA)) {
        uint32_t base = W(self + 0x118);
        uint32_t n = W(self + 0x11C) - base;
        uint32_t g = W(self);
        W(g + 4) = n;
        W(g + 0x10) = W(self + 0x114);
        W(g) = base;
        W(g + 0x14) = n;
        B(self + 0xEA) = 0;
    }
    return 1;
}

int32_t func_800D6208(uint32_t self) {   // sync
    if (!B(self + 0xE8))
        return 0;
    return overflow_eof(self) == -1 ? -1 : 0;
}

void func_800D6268(uint32_t self, uint32_t loc) {   // imbue (only while neither reading nor writing)
    if (!B(self + 0xE7) && !(W(self + 0xE8) & 0xFFFF0000u))
        func_800D4D48(self, loc);
}

void func_800D62A0(int initialize, int priority) {   // __static_initialization_and_destruction_0 (fstream unit)
    if (priority != 0xFFFF)
        return;
    if (initialize)
        func_800D3F30(SDAADDR(0x7490));
    else
        func_800D3F74(SDAADDR(0x7490), 2);
}
}
