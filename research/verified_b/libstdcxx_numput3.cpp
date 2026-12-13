// libstdc++ (GCC 2.95) num_put float insertion tail (0x800E81B4): localise the decimal point in [lo, hi) (0x800DF450),
// and with a non-empty grouping string group the integer digits -- on a stack copy of the grouping (0x800AD2C4) whose
// single size is repeated by appending it once more (push_back, growing through 0x800ADEB0) and whose first size is
// extended by the length of the part from the decimal point on (std::find 0x800E7A68), so only the integer digits
// are grouped (0x800DD804) -- then free the copy, take and clear the width (ios +0x18) and pad / write through
// 0x800E7B28 with '+' / '-'. The setjmp EH frame is stack-only.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80088140(void);
void func_800DF450(uint32_t lo, uint32_t hi, int32_t dp);
void func_800AD2C4(uint32_t self, uint32_t other);
uint32_t func_800E7A68(uint32_t first, uint32_t last, uint32_t val);
void func_800ADEB0(uint32_t self, uint32_t n);
int32_t func_800DD804(uint32_t lo, uint32_t hi, uint32_t grouping, int32_t sep, int32_t plus, int32_t minus, int32_t prefix);
void func_800C6FC8(uint32_t p);
void func_800ACF24(uint32_t p, uint32_t n);
void func_800E7B28(uint32_t ret, uint32_t s, uint32_t e, uint32_t sp, uint32_t flags, int32_t width, int32_t fill, int32_t plus,
                   int32_t minus);

uint32_t func_800E81B4(uint32_t ret, uint32_t lo, uint32_t hi, uint32_t sp, uint32_t ios, int32_t fill, int32_t dp, int32_t sep,
                       uint32_t grouping) {
    uint32_t s0 = W(sp), s1 = W(sp + 4);
    volatile uint8_t dpc[4];
    dpc[0] = (uint8_t)dp;
    func_80088140();
    func_800DF450(lo, hi, (int8_t)dpc[0]);
    if (W(grouping + 4) != W(grouping)) {
        volatile uint32_t t[4];
        uint32_t ts = (uint32_t)t;
        func_800AD2C4(ts, grouping);
        uint32_t q = func_800E7A68(lo, hi, (uint32_t)dpc);
        uint32_t gb = W(grouping);
        uint32_t gl = W(grouping + 4) - gb;
        if (gl == 1) {
            uint8_t c = B(gb);
            if (t[1] + 1 == t[3]) {
                uint32_t sz = t[1] - t[0];
                func_800ADEB0(ts, sz + (sz < 1 ? 1 : sz));
            }
            B(t[1] + 1) = 0;
            B(t[1]) = c;
            t[1] = t[1] + 1;
        }
        B(t[0]) = (uint8_t)(B(t[0]) + (hi - q));
        hi = lo + func_800DD804(lo, hi, ts, sep, '+', '-', 0);
        uint32_t p = t[0];
        uint32_t n = t[3] - p;
        if (p) {
            if (n > 0x80)
                func_800C6FC8(p);
            else
                func_800ACF24(p, n);
        }
    }
    uint32_t width = W(ios + 0x18);
    uint32_t flags = W(ios);
    W(ios + 0x18) = 0;
    volatile uint32_t s[2];
    s[0] = s0;
    s[1] = s1;
    func_800E7B28(ret, lo, hi, (uint32_t)s, flags, width, fill, '+', '-');
    return ret;
}
}
