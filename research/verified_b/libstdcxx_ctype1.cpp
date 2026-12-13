// GNU libstdc++ (GCC 2.95) ctype<char> and moneypunct<char> pieces (0x800D8524..0x800D8CE8). Facet layout: refcount
// word +0, delete-when-unreferenced flag +8, vtable +0xC; ctype<char>: classification table +0x14 (default
// 0x800FA498), owns-table flag +0x18, upper / lower maps 0x800FA898 / 0x800FA998; moneypunct: pos / neg format
// patterns +0x14 / +0x18. The constructor's EH cleanup frames are stack-only and unlinked before returning; only the
// normal path is expressed.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define TO_UPPER 0x800FA898u
#define TO_LOWER 0x800FA998u

extern "C" {
uint32_t func_80088140(void);                                     // __get_eh_context
void func_800C6FF0(uint32_t p);                                   // operator delete[]
void func_800D3EFC(uint32_t self, uint32_t flags);                // facet destructor
uint32_t func_800C9264(uint32_t dst, uint32_t src, uint32_t n);   // memmove
void func_800AD2C4(uint32_t str, uint32_t cstr);                  // string from C string

uint32_t func_800D8524(uint32_t self, uint32_t table, uint32_t del, uint32_t refs) {   // ctype<char>::ctype
    func_80088140();
    W(self) = 1;
    W(self + 0xC) = 0x80191F68u;
    W(self + 8) = refs == 0;
    W(self + 0xC) = 0x80192298u;
    if (table == 0)
        W(self + 0x14) = 0x800FA498u;
    else
        W(self + 0x14) = table;
    W(self + 0x18) = (table != 0 && del != 0) ? 1 : 0;
    return self;
}

void func_800D8760(uint32_t self, uint32_t flags) {   // ctype<char>::~ctype
    W(self + 0xC) = 0x80192298u;
    if (W(self + 0x18) && W(self + 0x14))
        func_800C6FF0(W(self + 0x14));
    func_800D3EFC(self, flags);
}

int32_t func_800D87C0(uint32_t self, uint32_t c) {   // do_toupper
    return (int8_t)B(TO_UPPER + (c & 0xFF));
}

int32_t func_800D87D8(uint32_t self, uint32_t c) {   // do_tolower
    return (int8_t)B(TO_LOWER + (c & 0xFF));
}

uint32_t func_800D87F0(uint32_t self, uint32_t lo, uint32_t hi) {   // do_toupper(lo, hi)
    for (; lo < hi; lo++)
        B(lo) = B(TO_UPPER + B(lo));
    return hi;
}

uint32_t func_800D8820(uint32_t self, uint32_t lo, uint32_t hi) {   // do_tolower(lo, hi)
    for (; lo < hi; lo++)
        B(lo) = B(TO_LOWER + B(lo));
    return hi;
}

uint32_t func_800D8850(uint32_t self, uint32_t c) {   // do_widen
    return c;
}

uint32_t func_800D8858(uint32_t self, uint32_t lo, uint32_t hi, uint32_t dst) {   // do_widen(lo, hi, dst)
    if (hi != lo)
        func_800C9264(dst, lo, hi - lo);
    return hi;
}

uint32_t func_800D8898(uint32_t self, uint32_t c) {   // do_narrow
    return c;
}

uint32_t func_800D88A0(uint32_t self, uint32_t lo, uint32_t hi, uint32_t dfault, uint32_t dst) {   // do_narrow(range)
    if (hi != lo)
        func_800C9264(dst, lo, hi - lo);
    return hi;
}

void func_800D88E0(uint32_t pos, uint32_t neg) {   // default money patterns {symbol, sign, none, value}
    B(pos + 3) = 4;
    B(pos) = 2;
    B(pos + 1) = 3;
    B(pos + 2) = 0;
    B(neg + 3) = 4;
    B(neg) = 2;
    B(neg + 1) = 3;
    B(neg + 2) = 0;
}

void func_800D8BA0(uint32_t self, uint32_t flags) {   // moneypunct<char>::~moneypunct
    W(self + 0xC) = 0x80192350u;
    func_800D3EFC(self, flags);
}

uint32_t func_800D8BD0(void) { return 0x20; }
uint32_t func_800D8BD8(void) { return 0x20; }

uint32_t func_800D8BE0(uint32_t ret) { func_800AD2C4(ret, 0x80246630u); return ret; }
uint32_t func_800D8C18(uint32_t ret) { func_800AD2C4(ret, 0x80246630u); return ret; }
uint32_t func_800D8C50(uint32_t ret) { func_800AD2C4(ret, 0x80246630u); return ret; }
uint32_t func_800D8C88(uint32_t ret) { func_800AD2C4(ret, 0x80246630u); return ret; }

uint32_t func_800D8CC0(uint32_t ret, uint32_t self) {   // do_pos_format
    W(ret) = W(self + 0x14);
    return ret;
}

uint32_t func_800D8CD0(uint32_t ret, uint32_t self) {   // do_neg_format
    W(ret) = W(self + 0x18);
    return ret;
}

int32_t func_800D8CE0(void) {   // do_frac_digits
    return 0;
}
}
