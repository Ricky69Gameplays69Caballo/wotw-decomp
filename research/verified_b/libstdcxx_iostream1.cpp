// libstdc++ (GCC 2.95) basic_iostream<char> deleting destructor (0x800EE8A0): install the iostream vtable 0x80191F98
// in the ios virtual base (+0x54; when not in charge, a stack copy with the this-adjustment halfword offset by the base
// distance 12), destroy the ostream part at +8 (0x800E5960, not in charge), then install the istream vtable
// 0x80191D10 -- always through a stack copy adjusted for base distance 8, as linked here -- and with flag 2 run the ios
// destructor (vtable 0x80191DA8, 0x800D6ACC), with flag 1 operator delete. Also __add_grouping (0x800EE9D4): insert the
// thousands separator into [first, last) in place (memmove 0x800C9264) following the grouping string (the last size
// repeats; non-positive sizes stop), skipping a leading sign and the base prefix, and return the new length.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))

extern "C" {
void func_800E5960(uint32_t self, uint32_t flags);
void func_800D6ACC(uint32_t ios, uint32_t flags);
void func_800C6FC8(uint32_t p);
uint32_t func_800C9264(uint32_t dst, uint32_t src, uint32_t n);

static inline void vt_copy(uint32_t self, uint32_t vt, volatile uint32_t *tmp, uint32_t base_off) {
    for (int i = 0; i < 6; i++)
        tmp[i] = W(vt + i * 4);
    W(W(self) + 0x54) = (uint32_t)tmp;
    uint16_t adj = H(vt + 8);
    *(volatile uint16_t *)&tmp[2] = (uint16_t)(adj + (self - (W(self) - base_off)));
}

void func_800EE8A0(uint32_t self, uint32_t flags) {
    volatile uint32_t t1[6], t2[6];
    W(W(self) + 0x54) = 0x80191F98u;
    if (flags == 0)
        vt_copy(self, 0x80191F98u, t1, 12);
    func_800E5960(self + 8, 0);
    W(W(self) + 0x54) = 0x80191D10u;
    vt_copy(self, 0x80191D10u, t2, 8);
    if (flags & 2) {
        W(W(self) + 0x54) = 0x80191DA8u;
        func_800D6ACC(W(self), 0);
    }
    if (flags & 1)
        func_800C6FC8(self);
}

int32_t func_800EE9D4(uint32_t first, uint32_t last, uint32_t grouping, int32_t sep, int32_t plus, int32_t minus, int32_t prefix) {
    if (first == last)
        return 0;
    int32_t sign = 0;
    int32_t c = (int8_t)B(first);
    if (c == plus || c == minus) {
        sign = 1;
        first++;
    }
    first += prefix;
    uint32_t idx = 0;
    uint32_t end = last;
    int32_t g = 0;
    for (;;) {
        if (idx < W(grouping + 4) - W(grouping))
            g = (int8_t)B(W(grouping) + idx);
        idx++;
        if (g <= 0 || g >= (int32_t)(end - first))
            break;
        last++;
        end -= g;
        int32_t n = (int32_t)(last - end);
        if (n > 0)
            func_800C9264(last + 1 - n, end, n);
        B(end) = (uint8_t)sep;
    }
    return (int32_t)(last - first) + sign + prefix;
}
}
