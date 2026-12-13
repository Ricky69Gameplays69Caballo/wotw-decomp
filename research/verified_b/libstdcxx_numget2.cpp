// GNU libstdc++ (GCC 2.95) num_get<char>::do_get(bool&) (0x800DC764). Without boolalpha (ios flags 0x100) it reads a
// long through the virtual integer extractor (facet vtable +0xC, slot +0x18) and accepts only 0 / 1 (else failbit).
// With boolalpha it matches the input against the cached numpunct's truename / falsename (ios+0x40, slots +0x28 /
// +0x30) character by character on the istreambuf_iterator {streambuf* +0, char +4, eof +5, valid +6}, sets the
// result (stored as a word) or failbit, eofbit at end of input, and frees both strings. EH cleanup frames are
// stack-only and unlinked; only normal-path effects are expressed.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);
typedef void (*RetFn)(uint32_t ret, uint32_t self);
typedef void (*LongFn)(uint32_t ret, uint32_t self, uint32_t beg, uint32_t end, uint32_t ios, uint32_t err,
                       uint32_t v);

struct Str {
    uint32_t begin, end, unused, cap;
};

extern "C" {
uint32_t func_80088140(void);                                       // __get_eh_context
uint32_t func_800D4084(uint32_t self, uint32_t other);              // locale copy ctor
void func_800D40D8(uint32_t self, uint32_t flags);                  // locale::~locale
void func_800C6FC8(uint32_t p);                                     // operator delete
void func_800ACF24(uint32_t p, uint32_t n);                         // node allocator deallocate

static inline void fill(volatile uint8_t *it) {
    uint32_t sb = *(volatile uint32_t *)it;
    uint32_t g = W(sb);
    int32_t c;
    if ((int32_t)W(g + 4) > 0) {
        c = B(W(g));
    } else {
        uint32_t vt = W(sb + 0xD0);
        c = ((VFn0)W(vt + 0x44))(sb + SH(vt + 0x40));
    }
    it[4] = (uint8_t)c;
    it[6] = 1;
    it[5] = c == -1;
}

static inline void peek_checked(volatile uint8_t *it) {
    if (*(volatile uint32_t *)it && !it[6])
        fill(it);
}

static inline void advance(volatile uint8_t *it) {
    uint32_t sb = *(volatile uint32_t *)it;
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
    it[6] = 0;
}

static inline void release(uint32_t p, uint32_t cap) {
    uint32_t n = cap - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
}

uint32_t func_800DC764(uint32_t ret, uint32_t self, uint32_t begp, uint32_t endp, uint32_t ios, uint32_t err,
                       uint32_t v) {
    volatile uint32_t beg[2], end[2];
    beg[0] = W(begp);
    beg[1] = W(begp + 4);
    end[0] = W(endp);
    end[1] = W(endp + 4);
    func_80088140();
    volatile uint8_t *bi = (volatile uint8_t *)beg, *ei = (volatile uint8_t *)end;
    if (!(W(ios) & 0x100)) {
        volatile uint32_t b2[2], e2[2], res[2], tmp[1];
        b2[0] = beg[0];
        b2[1] = beg[1];
        e2[0] = end[0];
        e2[1] = end[1];
        uint32_t vt = W(self + 0xC);
        ((LongFn)W(vt + 0x1C))((uint32_t)res, self + SH(vt + 0x18), (uint32_t)b2, (uint32_t)e2, ios, err,
                               (uint32_t)tmp);
        uint32_t e = W(err);
        if (!(e & 4)) {
            uint32_t t = tmp[0];
            if (t == 0 || t == 1)
                W(v) = t;
            else
                W(err) = e | 4;
        }
        W(ret) = res[0];
        W(ret + 4) = res[1];
        return ret;
    }
    uint32_t loc[1];
    func_800D4084((uint32_t)loc, ios + 0x1C);
    int tt = 1, tf = 1;
    uint32_t n = 0;
    uint32_t np = W(ios + 0x40);
    volatile Str tn, fn;
    uint32_t vt = W(np + 0xC);
    ((RetFn)W(vt + 0x2C))((uint32_t)&tn, np + SH(vt + 0x28));
    vt = W(np + 0xC);
    ((RetFn)W(vt + 0x34))((uint32_t)&fn, np + SH(vt + 0x30));
    for (;;) {
        peek_checked(bi);
        peek_checked(ei);
        if (bi[5] == ei[5])
            break;
        if (!bi[6])
            fill(bi);
        int8_t c = (int8_t)bi[4];
        int t = 0;
        if (tt)
            t = c == (int8_t)B(tn.begin + n);
        tt = t;
        int f = 0;
        if (tf)
            f = c == (int8_t)B(fn.begin + n);
        tf = f;
        n++;
        int stop;
        if (tt)
            stop = n >= tn.end - tn.begin || (f && n >= fn.end - fn.begin);
        else
            stop = !tf || n >= fn.end - fn.begin;
        if (tt && !stop && !f)
            stop = 0;
        advance(bi);
        if (stop)
            break;
    }
    if (tt && n < tn.end - tn.begin)
        tt = 0;
    if (tf && n < fn.end - fn.begin)
        tf = 0;
    if (tt || tf) {
        W(err) = 0;
        W(v) = (uint32_t)tt;
    } else {
        W(err) = 4;
    }
    peek_checked(bi);
    peek_checked(ei);
    if (bi[5] == ei[5])
        W(err) = W(err) | 2;
    W(ret) = beg[0];
    W(ret + 4) = beg[1];
    release(fn.begin, fn.cap);
    release(tn.begin, tn.cap);
    func_800D40D8((uint32_t)loc, 2);
    return ret;
}
}
