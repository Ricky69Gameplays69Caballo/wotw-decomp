// GNU libstdc++ (GCC 2.95) locale-facet unit pieces at 0x800DC2D0..0x800DC764: the unit's static init / destruction of a
// node-allocated vector at 0x80246630 (initialised through 0x800ADBC4 with 0x800FAAD0 under a dynamic EH cleanup frame,
// released through the node allocator / operator delete), two facet destructors (vtables 0x80191F18 / 0x80191EF0 at
// +0xC), a money_get do_get overload that forwards to the string extractor (vtable slot +0x18) into a temporary
// string and discards it, the grouping verifier (__verify_grouping), istreambuf_iterator post-increment, and a forwarder
// that copies two iterators and calls 0x800E95D8. EH frames are stack-only and unlinked; only normal-path effects.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);
typedef void (*GetFn)(uint32_t ret, uint32_t self, uint32_t beg, uint32_t end, uint32_t ios, uint32_t err,
                      uint32_t str);

extern "C" {
uint32_t func_80088140(void);                                       // __get_eh_context
void func_800ADBC4(uint32_t a, uint32_t b, uint32_t c);             // container / string initialisation
void func_800C6FC8(uint32_t p);                                     // operator delete
void func_800ACF24(uint32_t p, uint32_t n);                         // node allocator deallocate
void func_800D3EFC(uint32_t self, uint32_t flags);                  // facet destructor
uint32_t func_800D4084(uint32_t self, uint32_t other);              // locale copy ctor
void func_800D40D8(uint32_t self, uint32_t flags);                  // locale::~locale
void func_800E95D8(uint32_t ret, uint32_t beg, uint32_t end, uint32_t a, uint32_t b, uint32_t c, uint32_t d);

static inline void release(uint32_t p, uint32_t cap) {
    uint32_t n = cap - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
}

void func_800DC2D0(int initialize, int priority) {   // __static_initialization_and_destruction_0
    func_80088140();
    if (priority != 0xFFFF)
        return;
    if (initialize) {
        uint32_t scratch[2];
        func_800ADBC4(0x80246630u, 0x800FAAD0u, (uint32_t)scratch);
        return;
    }
    release(W(0x80246630u), W(0x80246630u + 0xC));
}

void func_800DC3A0(uint32_t self, uint32_t flags) {
    W(self + 0xC) = 0x80191F18u;
    func_800D3EFC(self, flags);
}

uint32_t func_800DC3D0(uint32_t ret, uint32_t self, uint32_t begp, uint32_t end, uint32_t ios, uint32_t err) {
    volatile uint32_t beg[2];
    uint32_t b0 = W(begp), b1 = W(begp + 4);
    func_80088140();
    uint32_t loc[1];
    func_800D4084((uint32_t)loc, ios + 0x1C);
    beg[0] = b0;
    beg[1] = b1;
    volatile uint32_t str[4];
    uint32_t a1[2], a2[2];
    uint32_t vt = W(self + 0xC);
    uint32_t obj = self + SH(vt + 0x18);
    func_800ADBC4((uint32_t)str, (uint32_t)a1, (uint32_t)a2);
    ((GetFn)W(vt + 0x1C))(ret, obj, (uint32_t)beg, end, ios, err, (uint32_t)str);
    release(str[0], str[3]);
    func_800D40D8((uint32_t)loc, 2);
    return ret;
}

void func_800DC560(uint32_t self, uint32_t flags) {
    W(self + 0xC) = 0x80191EF0u;
    func_800D3EFC(self, flags);
}

int func_800DC5E8(uint32_t lo, uint32_t hi, uint32_t glo, uint32_t ghi) {   // __verify_grouping
    if (lo == hi || glo == ghi)
        return 1;
    hi--;
    ghi--;
    while (lo != hi) {
        if (B(hi) != B(glo))
            return 0;
        hi--;
        if (glo != ghi)
            glo++;
    }
    return (int8_t)B(hi) <= (int8_t)B(glo);
}

uint32_t func_800DC660(uint32_t ret, uint32_t it) {   // istreambuf_iterator operator++(int)
    uint32_t sb = W(it);
    uint32_t c0 = W(it), c1 = W(it + 4);
    uint32_t g = W(sb);
    int32_t n = (int32_t)W(g + 4);
    if (n > 0) {
        uint32_t a2 = W(g + 0x14), cur = W(g);
        W(g + 4) = (uint32_t)(n - 1);
        W(g + 0x14) = a2 - 1;
        W(g) = cur + 1;
    } else {
        uint32_t vt = W(sb + 0xD0);
        ((VFn0)W(vt + 0x4C))(sb + SH(vt + 0x48));
    }
    B(it + 6) = 0;
    W(ret) = c0;
    W(ret + 4) = c1;
    return ret;
}

uint32_t func_800DC6F8(uint32_t ret, uint32_t self, uint32_t begp, uint32_t endp, uint32_t a, uint32_t b,
                       uint32_t c) {
    volatile uint32_t beg[2], end[2];
    beg[0] = W(begp);
    beg[1] = W(begp + 4);
    end[0] = W(endp);
    end[1] = W(endp + 4);
    func_800E95D8(ret, (uint32_t)beg, (uint32_t)end, a, b, c, 0);
    return ret;
}
}
