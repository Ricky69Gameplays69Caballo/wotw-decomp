// GNU libstdc++ (GCC 2.95) codecvt<char,char,mbstate_t> / collate<char> facets: facet destructors (vtables at +0xC,
// then the facet base destructor 0x800D3EFC), codecvt do_length (min(end-from, max)), the constant virtuals,
// do_unshift / do_in / do_out (no conversion: next pointers = start, result noconv 3), collate do_compare (memcmp then
// length), do_transform (copy [lo, hi) into an SGI string returned through the hidden pointer; EH cleanup frames are
// stack-only and unlinked) and do_hash (h = h*5 + signed char).
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_800D3EFC(uint32_t self, uint32_t flags);                  // facet destructor
int func_800C91D4(uint32_t a, uint32_t b, uint32_t n);              // memcmp
uint32_t func_80088140(void);                                       // __get_eh_context
void func_800AD25C(uint32_t str, uint32_t n);                       // string reserve
uint32_t func_800C9264(uint32_t dst, uint32_t src, uint32_t n);     // memmove

void func_800D81A0(uint32_t self, uint32_t flags) {
    W(self + 0xC) = 0x80192218u;
    func_800D3EFC(self, flags);
}

uint32_t func_800D81D0(uint32_t self, uint32_t state, uint32_t from, uint32_t end, uint32_t max) {   // do_length
    uint32_t n = end - from;
    return n <= max ? n : max;
}

int func_800D8200(void) { return 1; }
int func_800D8208(void) { return 1; }
int func_800D8210(void) { return 1; }

int func_800D8218(uint32_t self, uint32_t state, uint32_t to, uint32_t to_end, uint32_t to_next) {   // do_unshift
    W(to_next) = to;
    return 3;
}

int func_800D8224(uint32_t self, uint32_t state, uint32_t from, uint32_t from_end, uint32_t from_next, uint32_t to,
                  uint32_t to_end, uint32_t to_next) {   // do_in
    W(from_next) = from;
    W(to_next) = to;
    return 3;
}

int func_800D8234(uint32_t self, uint32_t state, uint32_t from, uint32_t from_end, uint32_t from_next, uint32_t to,
                  uint32_t to_end, uint32_t to_next) {   // do_out
    W(from_next) = from;
    W(to_next) = to;
    return 3;
}

void func_800D8244(uint32_t self, uint32_t flags) {
    W(self + 0xC) = 0x80192268u;
    func_800D3EFC(self, flags);
}

int func_800D8274(uint32_t self, uint32_t lo1, uint32_t hi1, uint32_t lo2, uint32_t hi2) {   // collate do_compare
    int32_t n1 = (int32_t)(hi1 - lo1), n2 = (int32_t)(hi2 - lo2);
    int r = func_800C91D4(lo1, lo2, (uint32_t)(n1 <= n2 ? n1 : n2));
    if (r == 0 && n1 != n2)
        r = n1 >= n2 ? 1 : -1;
    return r;
}

uint32_t func_800D82E8(uint32_t ret, uint32_t self, uint32_t lo, uint32_t hi) {   // collate do_transform
    func_80088140();
    W(ret + 4) = 0;
    W(ret) = 0;
    W(ret + 0xC) = 0;
    uint32_t n = hi - lo;
    func_800AD25C(ret, n + 1);
    uint32_t e = W(ret);
    if (hi != lo)
        e = func_800C9264(e, lo, n) + n;
    W(ret + 4) = e;
    B(e) = 0;
    return ret;
}

int32_t func_800D84F4(uint32_t self, uint32_t lo, uint32_t hi) {   // collate do_hash
    int32_t h = 0;
    for (; lo < hi; lo++)
        h = h * 5 + (int8_t)B(lo);
    return h;
}
}
