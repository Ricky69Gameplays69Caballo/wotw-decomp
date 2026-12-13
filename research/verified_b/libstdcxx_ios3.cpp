// GNU libstdc++ (GCC 2.95) basic_ios<char>::imbue (0x800D6BB4): imbue the ios_base part (old locale comes back
// through the hidden result pointer), forward to the streambuf (pubimbue) when there is one, re-cache the ctype
// (+0x3C) and num-facet (+0x40) pointers, and copy the numpunct grouping string into the member string at +0x44
// (SGI-style string {begin +0, end +4, end_of_storage +0xC}: in-place copy, erase or append, reallocating through the
// node allocator / operator new and throwing length_error on overflow). The EH cleanup frames GCC links into the
// context chain around the temporaries are stack-only and fully unlinked; only normal-path effects are expressed.
#include <stdint.h>

#define SDAADDR(off) (0x802613A0u - (off))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef void (*StrFn)(uint32_t ret, uint32_t self);

extern "C" {
uint32_t func_80088140(void);                                     // __get_eh_context
uint32_t func_800D6660(uint32_t ret, uint32_t self, uint32_t loc);   // ios_base::imbue
uint32_t func_800D7990(uint32_t ret, uint32_t sb, uint32_t loc);  // basic_streambuf::pubimbue
void func_800D40D8(uint32_t self, uint32_t flags);                // locale::~locale
uint32_t func_800D4084(uint32_t self, uint32_t other);            // locale copy ctor
uint32_t func_800D41A8(uint32_t loc, uint32_t id);                // facet lookup (may be 0)
uint32_t func_800C9264(uint32_t dst, uint32_t src, uint32_t n);   // memmove
void func_800AD234(uint32_t str);                                 // throw length_error
uint32_t func_800C6F38(uint32_t n);                               // operator new
uint32_t func_800AD198(uint32_t n);                               // node allocator allocate
void func_800C6FC8(uint32_t p);                                   // operator delete
void func_800ACF24(uint32_t p, uint32_t n);                       // node allocator deallocate

static inline void release(uint32_t p, uint32_t n) {
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
}

uint32_t func_800D6BB4(uint32_t ret, uint32_t self, uint32_t loc) {   // basic_ios<char>::imbue
    func_80088140();
    uint32_t old[1];
    func_800D6660((uint32_t)old, self, loc);
    uint32_t sb = W(self + 0x5C);
    if (sb) {
        uint32_t t[1];
        func_800D7990((uint32_t)t, sb, loc);
        func_800D40D8((uint32_t)t, 2);
    }
    W(self + 0x3C) = func_800D41A8(loc, SDAADDR(0x7A58));
    uint32_t np = func_800D41A8(loc, SDAADDR(0x7A48));
    W(self + 0x40) = np;
    volatile uint32_t str[4];
    uint32_t vt = W(np + 0xC);
    ((StrFn)W(vt + 0x24))((uint32_t)str, np + SH(vt + 0x20));
    uint32_t dst = self + 0x44;
    if ((uint32_t)str != dst) {
        uint32_t src = str[0], srcend = str[1], d = W(dst);
        while (src != srcend && d != W(dst + 4)) {
            B(d) = B(src);
            src++;
            d++;
        }
        if (src == srcend) {
            uint32_t e = W(dst + 4);
            if (d != e) {
                func_800C9264(d, e, 1);
                W(dst + 4) = W(dst + 4) - (e - d);
            }
        } else {
            uint32_t n = srcend - src;
            uint32_t sz = W(dst + 4) - W(dst);
            if (n > 0xFFFFFFFEu || sz > 0xFFFFFFFEu - n)
                func_800AD234(dst);
            if (sz + n > W(dst + 0xC) - W(dst) - 1) {
                uint32_t cap = sz + (sz >= n ? sz : n) + 1;
                uint32_t p = cap == 0 ? 0 : (cap > 0x80 ? func_800C6F38(cap) : func_800AD198(cap));
                uint32_t ob = W(dst), oe = W(dst + 4);
                uint32_t q = oe != ob ? func_800C9264(p, ob, oe - ob) + (oe - ob) : p;
                uint32_t ne = srcend != src ? func_800C9264(q, src, n) + n : q;
                B(ne) = 0;
                release(W(dst), W(dst + 0xC) - W(dst));
                W(dst + 4) = ne;
                W(dst + 0xC) = p + cap;
                W(dst) = p;
            } else {
                uint32_t e = W(dst + 4);
                if (srcend != src + 1)
                    func_800C9264(e + 1, src + 1, srcend - (src + 1));
                B(W(dst + 4) + n) = 0;
                B(W(dst + 4)) = B(src);
                W(dst + 4) = W(dst + 4) + n;
            }
        }
    }
    release(str[0], str[3] - str[0]);
    func_800D4084(ret, (uint32_t)old);
    func_800D40D8((uint32_t)old, 2);
    return ret;
}
}
