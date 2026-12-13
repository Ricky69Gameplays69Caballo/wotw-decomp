// GNU libstdc++ (GCC 2.95) moneypunct<char, true> (0x800D8CE8..0x800D90BC), same shape as the non-international
// moneypunct in libstdcxx_ctype1.cpp / ctype2.cpp but with vtable 0x801922F0: constructor (facet base, default
// patterns), destructor, decimal / thousands separator ' ', the four empty strings (grouping, curr_symbol,
// positive_sign, negative_sign built from 0x80246630), pos / neg format and frac_digits 0. The constructor's EH
// cleanup frames are stack-only and unlinked before returning; only the normal path is expressed.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80088140(void);                         // __get_eh_context
void func_800D88E0(uint32_t pos, uint32_t neg);       // default money patterns
void func_800D3EFC(uint32_t self, uint32_t flags);    // facet destructor
void func_800AD2C4(uint32_t str, uint32_t cstr);      // string from C string

uint32_t func_800D8CE8(uint32_t self, uint32_t refs) {
    func_80088140();
    W(self) = 1;
    W(self + 0xC) = 0x80191F68u;
    W(self + 8) = refs == 0;
    W(self + 0xC) = 0x801922F0u;
    func_800D88E0(self + 0x14, self + 0x18);
    return self;
}

void func_800D8F74(uint32_t self, uint32_t flags) {
    W(self + 0xC) = 0x801922F0u;
    func_800D3EFC(self, flags);
}

uint32_t func_800D8FA4(void) { return 0x20; }
uint32_t func_800D8FAC(void) { return 0x20; }

uint32_t func_800D8FB4(uint32_t ret) { func_800AD2C4(ret, 0x80246630u); return ret; }
uint32_t func_800D8FEC(uint32_t ret) { func_800AD2C4(ret, 0x80246630u); return ret; }
uint32_t func_800D9024(uint32_t ret) { func_800AD2C4(ret, 0x80246630u); return ret; }
uint32_t func_800D905C(uint32_t ret) { func_800AD2C4(ret, 0x80246630u); return ret; }

uint32_t func_800D9094(uint32_t ret, uint32_t self) {
    W(ret) = W(self + 0x14);
    return ret;
}

uint32_t func_800D90A4(uint32_t ret, uint32_t self) {
    W(ret) = W(self + 0x18);
    return ret;
}

int32_t func_800D90B4(void) {
    return 0;
}
}
