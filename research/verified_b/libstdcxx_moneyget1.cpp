// GNU libstdc++ (GCC 2.95) money_get<char>::do_get(beg, end, intl, ios, err, long double& units) (0x800DAA08).
// istreambuf_iterator<char> by value: {streambuf* +0, cached char +4, at-eof +5, char-valid +6}. Collects the digits
// into a temporary SGI string through the virtual extractor (facet vtable at +0xC, slot +0x18), appends a NUL and
// converts with 0x800ED904 when no error (other than eof) occurred, compares the returned iterator with end (peeking a
// char through sgetc / underflow when needed) to set eofbit, returns the iterator through the hidden pointer and frees
// the string storage. The EH cleanup frame GCC registers for the string is stack-only and unlinked; only the normal
// path is expressed.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef void (*ExtractFn)(uint32_t ret, uint32_t self, uint32_t beg, uint32_t end, uint32_t intl, uint32_t ios,
                          uint32_t err, uint32_t str);
typedef int32_t (*VFn0)(uint32_t self);

extern "C" {
uint32_t func_80088140(void);                                  // __get_eh_context
void func_800AD8E0(uint32_t str);                              // string / vector default init
void func_800ADEB0(uint32_t str, uint32_t n);                  // reserve
void func_800ED904(uint32_t *beg, uint32_t *end, uint32_t units);   // convert digits to the value
void func_800C6FC8(uint32_t p);                                // operator delete
void func_800ACF24(uint32_t p, uint32_t n);                    // node allocator deallocate

static inline void peek(volatile uint32_t *it) {   // istreambuf_iterator: make sure the current char is cached
    uint32_t sb = it[0];
    volatile uint8_t *b = (volatile uint8_t *)&it[1];
    if (sb == 0 || b[2])
        return;
    uint32_t g = W(sb);
    int32_t c;
    if ((int32_t)W(g + 4) > 0) {
        c = B(W(g));
    } else {
        uint32_t vt = W(sb + 0xD0);
        c = ((VFn0)W(vt + 0x44))(sb + SH(vt + 0x40));
    }
    b[0] = (uint8_t)c;
    b[2] = 1;
    b[1] = c == -1;
}

uint32_t func_800DAA08(uint32_t ret, uint32_t self, uint32_t begp, uint32_t endp, uint32_t intl, uint32_t ios,
                       uint32_t err, uint32_t units) {
    volatile uint32_t beg[2], end[2];
    beg[0] = W(begp);
    beg[1] = W(begp + 4);
    end[0] = W(endp);
    end[1] = W(endp + 4);
    func_80088140();
    volatile uint32_t str[4];
    func_800AD8E0((uint32_t)str);
    volatile uint32_t b2[2], e2[2], out[2];
    e2[0] = end[0];
    e2[1] = end[1];
    b2[0] = beg[0];
    b2[1] = beg[1];
    uint32_t vt = W(self + 0xC);
    ((ExtractFn)W(vt + 0x1C))((uint32_t)out, self + SH(vt + 0x18), (uint32_t)b2, (uint32_t)e2, intl, ios, err,
                              (uint32_t)str);
    beg[0] = out[0];
    beg[1] = out[1];
    uint32_t e = W(err);
    if (e == 0 || e == 2) {
        uint32_t fin = str[1];
        if (fin + 1 == str[3]) {
            uint32_t size = fin - str[0];
            func_800ADEB0((uint32_t)str, size + (size >= 1 ? size : 1));
        }
        B(str[1] + 1) = 0;
        B(str[1]) = 0;
        str[1] = str[1] + 1;
        uint32_t pb[1], pe[1];
        pb[0] = str[0];
        pe[0] = str[1];
        func_800ED904(pb, pe, units);
    }
    peek(beg);
    peek(end);
    if (((volatile uint8_t *)&beg[1])[1] == ((volatile uint8_t *)&end[1])[1])
        W(err) = W(err) | 2;
    W(ret) = beg[0];
    W(ret + 4) = beg[1];
    uint32_t p = str[0];
    uint32_t n = str[3] - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
    return ret;
}
}
