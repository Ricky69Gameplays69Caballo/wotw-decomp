// libstdc++ (GCC 2.95) num_put<char>::do_put for double (0x800E83B8, formatter 0x800DEF40) and long double
// (0x800E8478, formatter 0x800DF1C8): format the value (still in f1) with the ios flags / precision into a stack
// buffer, fetch decimal_point / thousands_sep from the numpunct (ios +0x40, vtable +0xC slots +0x10 / +0x18) and
// finish through 0x800E81B4 with the grouping string at ios +0x44.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);

extern "C" {
uint32_t func_800DEF40(uint32_t buf, uint32_t flags, int32_t prec, double v);
uint32_t func_800DF1C8(uint32_t buf, uint32_t flags, int32_t prec, double v);
void func_800E81B4(uint32_t ret, uint32_t lo, uint32_t hi, uint32_t sp, uint32_t ios, int32_t fill, int32_t dp, int32_t sep,
                   uint32_t grouping);

static inline uint32_t finish(uint32_t ret, uint32_t s0, uint32_t s1, uint32_t ios, int32_t fill, volatile uint8_t *buf, uint32_t end) {
    volatile uint32_t s[2];
    s[0] = s0;
    s[1] = s1;
    uint32_t np = W(ios + 0x40);
    uint32_t vt = W(np + 0xC);
    int32_t dp = (int8_t)((VFn0)W(vt + 0x14))(np + SH(vt + 0x10));
    vt = W(np + 0xC);
    int32_t sep = (int8_t)((VFn0)W(vt + 0x1C))(np + SH(vt + 0x18));
    func_800E81B4(ret, (uint32_t)buf, end, (uint32_t)s, ios, fill, dp, sep, ios + 0x44);
    return ret;
}

uint32_t func_800E83B8(uint32_t ret, uint32_t sp, uint32_t ios, int32_t fill, double v) {
    volatile uint8_t buf[0x80];
    uint32_t s0 = W(sp), s1 = W(sp + 4);
    uint32_t end = func_800DEF40((uint32_t)buf, W(ios), (int32_t)W(ios + 0x14), v);
    return finish(ret, s0, s1, ios, fill, buf, end);
}

uint32_t func_800E8478(uint32_t ret, uint32_t sp, uint32_t ios, int32_t fill, double v) {
    volatile uint8_t buf[0x80];
    uint32_t s0 = W(sp), s1 = W(sp + 4);
    uint32_t end = func_800DF1C8((uint32_t)buf, W(ios), (int32_t)W(ios + 0x14), v);
    return finish(ret, s0, s1, ios, fill, buf, end);
}
}
