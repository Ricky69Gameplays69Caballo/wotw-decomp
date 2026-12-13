// GNU libstdc++ (GCC 2.95) numpunct<char> unit (0x800DF450..0x800DF790): replace '.' by the locale's decimal point in
// a formatted range, do_decimal_point '.' / do_thousands_sep ',', do_grouping (empty string), do_truename / do_falsename
// (strings at 0x80246640 / 0x80246650), the facet destructor (vtable 0x801923B0 at +0xC), and the unit's static init /
// destruction of three node-allocated containers at 0x80246640 / 0x80246650 / 0x80246660 (initialised through
// 0x800ADBC4 from 0x800FAF7C / 0x800FAF84 / 0x800FAF8C under dynamic EH cleanup frames, which are stack-only).
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80088140(void);                             // __get_eh_context
void func_800AD8E0(uint32_t str);                         // empty string
void func_800AD2C4(uint32_t str, uint32_t cstr);          // string from C string
void func_800ADBC4(uint32_t a, uint32_t b, uint32_t c);   // container / string initialisation
void func_800D3EFC(uint32_t self, uint32_t flags);        // facet destructor
void func_800C6FC8(uint32_t p);                           // operator delete
void func_800ACF24(uint32_t p, uint32_t n);               // node allocator deallocate

void func_800DF450(uint32_t lo, uint32_t hi, uint32_t dp) {
    volatile uint8_t tmp[2];
    tmp[0] = (uint8_t)dp;
    tmp[1] = '.';
    for (; lo != hi; lo++)
        if ((int8_t)B(lo) == '.')
            B(lo) = tmp[0];
}

int32_t func_800DF49C(void) {
    return '.';
}

int32_t func_800DF4A4(void) {
    return ',';
}

uint32_t func_800DF4AC(uint32_t ret) {
    func_800AD8E0(ret);
    return ret;
}

uint32_t func_800DF4DC(uint32_t ret) {
    func_800AD2C4(ret, 0x80246640u);
    return ret;
}

uint32_t func_800DF514(uint32_t ret) {
    func_800AD2C4(ret, 0x80246650u);
    return ret;
}

void func_800DF54C(uint32_t self, uint32_t flags) {
    W(self + 0xC) = 0x801923B0u;
    func_800D3EFC(self, flags);
}

static inline void release(uint32_t obj) {
    uint32_t p = W(obj), n = W(obj + 0xC) - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
}

void func_800DF57C(int initialize, int priority) {   // __static_initialization_and_destruction_0
    func_80088140();
    if (priority != 0xFFFF)
        return;
    if (initialize) {
        uint32_t scratch[2];
        func_800ADBC4(0x80246640u, 0x800FAF7Cu, (uint32_t)scratch);
        func_800ADBC4(0x80246650u, 0x800FAF84u, (uint32_t)scratch);
        func_800ADBC4(0x80246660u, 0x800FAF8Cu, (uint32_t)scratch);
        return;
    }
    release(0x80246660u);
    release(0x80246650u);
    release(0x80246640u);
}
}
