// libstdc++ (GCC 2.95) helper 0x800ED904: read a decimal number from a char range into a double (0x800ED700 with base
// 10, no digits yet, not negated, separator ' ' and an empty grouping string built by 0x800AD8E0), then release the
// string's storage. The setjmp EH frame is stack-only.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80088140(void);
void func_800AD8E0(uint32_t s);
int func_800ED700(uint32_t pp, uint32_t endp, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping,
                  uint32_t flag);
void func_800C6FC8(uint32_t p);
void func_800ACF24(uint32_t p, uint32_t n);

int func_800ED904(uint32_t pp, uint32_t endp, uint32_t out) {
    func_80088140();
    volatile uint32_t s[4];
    volatile uint8_t flag[4];
    func_800AD8E0((uint32_t)s);
    flag[0] = 0;
    int r = func_800ED700(pp, endp, 10, out, 0, 0, ' ', (uint32_t)s, (uint32_t)flag);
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
