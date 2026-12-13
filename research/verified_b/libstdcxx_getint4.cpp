// libstdc++ (GCC 2.95) num_get<char>::do_get bodies for long (0x800E95D8), unsigned short (0x800E9C48), unsigned long
// (0x800EA2A0), unsigned int (0x800EA8F8), unsigned long long (0x800EBF70) and long long (0x800EC660): scan the prefix (0x800E885C -> base / negative / zero-seen); at end of
// input a lone "0" stores 0 (halfword for unsigned short) and succeeds; otherwise read digits with the type's reader
// (0x800E9274 / 0x800E98DC / 0x800E9F4C / 0x800EA5A4 / 0x800EBB9C / 0x800EC27C; the zero store is 64-bit for the last two) using the numpunct's thousands_sep (ios +0x40, vtable +0xC slot
// +0x18) and grouping (ios +0x44). err gets failbit (4) on failure and eofbit (2) when the input ran out; the begin
// iterator is returned through ret.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);
typedef int (*Reader)(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping,
                      uint32_t flag);

extern "C" {
uint32_t func_800E885C(uint32_t beg, uint32_t end, uint32_t ios, uint32_t x);
int func_800E9274(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping, uint32_t flag);
int func_800E98DC(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping, uint32_t flag);
int func_800E9F4C(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping, uint32_t flag);
int func_800EA5A4(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping, uint32_t flag);
int func_800EBB9C(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping, uint32_t flag);
int func_800EC27C(uint32_t beg, uint32_t end, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping, uint32_t flag);

static inline void load(uint32_t it, uint32_t sb) {
    uint32_t g = W(sb);
    int32_t c;
    if ((int32_t)W(g + 4) > 0) {
        c = B(W(g));
    } else {
        uint32_t vt = W(sb + 0xD0);
        c = ((VFn0)W(vt + 0x44))(sb + SH(vt + 0x40));
    }
    B(it + 6) = 1;
    B(it + 4) = (uint8_t)c;
    B(it + 5) = c == -1;
}

static inline void peek(uint32_t it) {
    uint32_t sb = W(it);
    if (sb != 0 && B(it + 6) == 0)
        load(it, sb);
}

static inline uint32_t do_get(Reader rd, int half, uint32_t ret, uint32_t beg, uint32_t end, uint32_t ios, uint32_t err, uint32_t out,
                              uint32_t x) {
    uint32_t np = W(ios + 0x40);
    uint32_t r = func_800E885C(beg, end, ios, x);
    int32_t zero = r & 1;
    int ok;
    peek(beg);
    peek(end);
    if (B(beg + 5) == B(end + 5)) {
        if (zero > 0) {
            if (half == 1) {
                H(out) = 0;
            } else if (half == 2) {
                W(out) = 0;
                W(out + 4) = 0;
            } else {
                W(out) = 0;
            }
            ok = 1;
        } else {
            ok = 0;
        }
    } else {
        int32_t base = (int32_t)r >> 2;
        int neg = (r >> 1) & 1;
        uint32_t vt = W(np + 0xC);
        int32_t sep = (int8_t)((VFn0)W(vt + 0x1C))(np + SH(vt + 0x18));
        volatile uint8_t flag[4];
        flag[0] = 0;
        ok = rd(beg, end, base, out, zero, neg, sep, ios + 0x44, (uint32_t)flag);
    }
    W(err) = ok ? 0 : 4;
    peek(beg);
    peek(end);
    if (B(end + 5) == B(beg + 5))
        W(err) = W(err) | 2;
    W(ret) = W(beg);
    W(ret + 4) = W(beg + 4);
    return ret;
}

uint32_t func_800E95D8(uint32_t ret, uint32_t beg, uint32_t end, uint32_t ios, uint32_t err, uint32_t out, uint32_t x) {
    return do_get(func_800E9274, 0, ret, beg, end, ios, err, out, x);
}

uint32_t func_800E9C48(uint32_t ret, uint32_t beg, uint32_t end, uint32_t ios, uint32_t err, uint32_t out, uint32_t x) {
    return do_get(func_800E98DC, 1, ret, beg, end, ios, err, out, x);
}

uint32_t func_800EA2A0(uint32_t ret, uint32_t beg, uint32_t end, uint32_t ios, uint32_t err, uint32_t out, uint32_t x) {
    return do_get(func_800E9F4C, 0, ret, beg, end, ios, err, out, x);
}

uint32_t func_800EA8F8(uint32_t ret, uint32_t beg, uint32_t end, uint32_t ios, uint32_t err, uint32_t out, uint32_t x) {
    return do_get(func_800EA5A4, 0, ret, beg, end, ios, err, out, x);
}

uint32_t func_800EBF70(uint32_t ret, uint32_t beg, uint32_t end, uint32_t ios, uint32_t err, uint32_t out, uint32_t x) {
    return do_get(func_800EBB9C, 2, ret, beg, end, ios, err, out, x);
}

uint32_t func_800EC660(uint32_t ret, uint32_t beg, uint32_t end, uint32_t ios, uint32_t err, uint32_t out, uint32_t x) {
    return do_get(func_800EC27C, 2, ret, beg, end, ios, err, out, x);
}
}
