// GNU libstdc++ (GCC 2.95) float-conversion helpers: 0x800DDE20 64x64 -> 128-bit unsigned multiply (high half to *hi,
// low half to *lo, both as {hi word, lo word}), 0x800DDF44 normalise a 128-bit product back to a 64-bit mantissa
// (shift left once when the top bit is clear -- reporting it through *shifted -- with the all-ones overflow special
// case, then round to nearest even on the dropped half; a carry out to zero becomes 1).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_800DDE20(uint32_t xh, uint32_t xl, uint32_t yh, uint32_t yl, uint32_t hi, uint32_t lo) {
    uint64_t a = xl, b = xh, c = yl, d = yh;
    uint64_t ll = a * c, lh = a * d, hl = b * c, hh = b * d;
    uint64_t mid = (ll >> 32) + (uint32_t)lh + (uint32_t)hl;
    uint64_t low = (mid << 32) | (uint32_t)ll;
    uint64_t high = hh + (lh >> 32) + (hl >> 32) + (mid >> 32);
    W(lo) = (uint32_t)(low >> 32);
    W(lo + 4) = (uint32_t)low;
    W(hi) = (uint32_t)(high >> 32);
    W(hi + 4) = (uint32_t)high;
}

void func_800DDF44(uint32_t dst, uint32_t shifted, uint32_t mh, uint32_t ml, uint32_t rh, uint32_t rl) {
    W(shifted) = 0;
    if (!(mh & 0x80000000u)) {
        if (mh == 0x7FFFFFFFu && ml == 0xFFFFFFFFu && (rh >> 30) == 3) {
            W(dst) = 0x80000000u;
            W(dst + 4) = 0;
            return;
        }
        W(dst) = (mh << 1) | (ml >> 31);
        W(dst + 4) = (ml << 1) | (rh >> 31);
        uint32_t nh = (rh << 1) | (rl >> 31), nl = rl << 1;
        rh = nh;
        rl = nl;
        W(shifted) = 1;
    } else {
        W(dst) = mh;
        W(dst + 4) = ml;
    }
    if (!(rh & 0x80000000u))
        return;
    uint32_t h = W(dst), l = W(dst + 4);
    if (!(l & 1) && rh == 0x80000000u && rl == 0)
        return;
    uint64_t v = (((uint64_t)h << 32) | l) + 1;
    W(dst) = (uint32_t)(v >> 32);
    W(dst + 4) = (uint32_t)v;
    if ((W(dst) | W(dst + 4)) == 0) {
        v = v + 1;
        W(dst) = (uint32_t)(v >> 32);
        W(dst + 4) = (uint32_t)v;
    }
}
}
