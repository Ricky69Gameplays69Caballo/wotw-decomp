// libstdc++ (GCC 2.95) time_get helpers: 0x800E5ECC forwards to __match_parallel (0x800E5B34) with a zero fifth
// argument; 0x800E624C reads a decimal number (0x800E5EF0 with base 10, no digits yet, not negated, separator ' ' and
// an empty grouping string built on the stack by 0x800AD8E0), then releases the string's storage (operator delete
// above 0x80 bytes, else the node allocator). The setjmp EH frame is stack-only.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_800E5B34(uint32_t beg, uint32_t end, uint32_t names, uint32_t names_end, uint32_t z);
uint32_t func_80088140(void);
void func_800AD8E0(uint32_t s);
int func_800E5EF0(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping);
void func_800C6FC8(uint32_t p);
void func_800ACF24(uint32_t p, uint32_t n);

uint32_t func_800E5ECC(uint32_t beg, uint32_t end, uint32_t names, uint32_t names_end) {
    return func_800E5B34(beg, end, names, names_end, 0);
}

int func_800E624C(uint32_t beg, uint32_t end, uint32_t out) {
    func_80088140();
    volatile uint32_t s[4];
    func_800AD8E0((uint32_t)s);
    int r = func_800E5EF0(beg, end, 10, out, 0, 0, ' ', (uint32_t)s);
    uint32_t p = s[0];
    uint32_t n = s[3] - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
    return r;
}
}
