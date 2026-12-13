// UNVERIFIED draft (STRUCTURE-LEVEL). func_800C880C (0x800C880C, 2444 B) = MSL qsort core  qsort(base = r3, nmemb = r4, size = r5, compare = r6).
// It specialises on alignment: when base and size are multiples of 4 the element swaps/compares are word-based (r18 = 1; size == 4 -> r18 = 0,
// "single-word element" mode), otherwise byte-wise copying is used (r18 = 2).  Algorithm by element count:
//   nmemb <= 6          : insertion sort (the three copies of the insertion loop at 0x800C8874..0x800C8950, one per element mode)
//   7 <= nmemb <= 0x28  : median-of-3 pivot choice (0x800C8C58..0x800C8DB0), then partitioning (two scans, 0x800C8DB8..0x800C8F50)
//   nmemb > 0x28        : median-of-9 ("ninther") pivot choice (0x800C8974..0x800C8C54), then the same partitioning
// After partitioning the smaller side is handled by recursion (0x800C916C calls this function) and the larger side by looping.
#include "H_common.h"
extern "C" {

typedef int (*Compare)(const void *, const void *);

static inline void swap_elems(uint8_t *a, uint8_t *b, uint32_t size, int mode) {
    if (mode == 0) { uint32_t t = *reinterpret_cast<uint32_t *>(a); *reinterpret_cast<uint32_t *>(a) = *reinterpret_cast<uint32_t *>(b); *reinterpret_cast<uint32_t *>(b) = t; }
    else if (mode == 1) { for (uint32_t i = 0; i < size; i += 4) { uint32_t t = *reinterpret_cast<uint32_t *>(a + i); *reinterpret_cast<uint32_t *>(a + i) = *reinterpret_cast<uint32_t *>(b + i); *reinterpret_cast<uint32_t *>(b + i) = t; } }
    else { for (uint32_t i = 0; i < size; ++i) { uint8_t t = a[i]; a[i] = b[i]; b[i] = t; } }
}

void func_800C880C(void *base_, uint32_t nmemb, uint32_t size, Compare compare) {
    uint8_t *base = static_cast<uint8_t *>(base_);
    const int mode = (((reinterpret_cast<uintptr_t>(base) | size) & 3u) == 0u) ? (size == 4 ? 0 : 1) : 2;      // r18 : 0 = one word, 1 = word loop, 2 = bytes
    while (nmemb > 1) {
        if (nmemb <= 6) {                                                      // insertion sort
            for (uint32_t i = 1; i < nmemb; ++i)
                for (uint8_t *p = base + i * size; p > base && compare(p - size, p) > 0; p -= size) swap_elems(p - size, p, size, mode);
            return;
        }
        // pivot selection: median of 3 (first, middle, last) when nmemb <= 0x28, median of three medians-of-3 otherwise
        uint8_t *lo = base, *mid = base + (nmemb / 2) * size, *hi = base + (nmemb - 1) * size;
        auto med3 = [&](uint8_t *a, uint8_t *b, uint8_t *c) {
            return compare(a, b) < 0 ? (compare(b, c) < 0 ? b : (compare(a, c) < 0 ? c : a)) : (compare(b, c) > 0 ? b : (compare(a, c) > 0 ? c : a)); };
        uint8_t *pivot;
        if (nmemb > 0x28) { const uint32_t step = (nmemb / 8) * size; pivot = med3(med3(lo, lo + step, lo + 2 * step), med3(mid - step, mid, mid + step), med3(hi - 2 * step, hi - step, hi)); }
        else pivot = med3(lo, mid, hi);
        swap_elems(base, pivot, size, mode);                                   // pivot to the front
        uint8_t *i = base, *j = base + nmemb * size;                           // Hoare-style partition around base[0]
        for (;;) {
            do { i += size; } while (i < j && compare(i, base) < 0);
            do { j -= size; } while (j > base && compare(j, base) > 0);
            if (i >= j) break;
            swap_elems(i, j, size, mode);
        }
        swap_elems(base, j, size, mode);                                       // pivot into place
        const uint32_t left = static_cast<uint32_t>((j - base) / size), right = nmemb - left - 1;
        if (left < right) { func_800C880C(base, left, size, compare); base = j + size; nmemb = right; }       // recurse into the smaller part, loop on the larger
        else              { func_800C880C(j + size, right, size, compare); nmemb = left; }
    }
}
}
