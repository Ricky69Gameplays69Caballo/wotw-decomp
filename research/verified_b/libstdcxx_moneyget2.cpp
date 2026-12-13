// GNU libstdc++ (GCC 2.95) money_get<char>::do_get(beg, end, intl, ios, err, string& units) (0x800D90BC): the
// money_base::pattern driven extractor. istreambuf_iterator<char> by value {streambuf* +0, cached char +4, at-eof +5,
// char-valid +6}. Facets come from the stream's locale: moneypunct<char,false> (id SDA -0x7A4C), moneypunct<char,true>
// (-0x7A50, used when intl) and ctype<char> (-0x7A58, mask table at +0x14, space = 8). Pattern parts: none 0 /
// space 1 (skip blanks; a trailing blank in the last slot fails, a mandatory space must be present), symbol 2 (matched
// through 0x800EC96C, required when showbase), sign 3 (first char of either sign string; GCC 2.95 libstdc++
// increments the first char of the negative sign when the positive one is empty -- reproduced), value 4 (digits /
// grouping through 0x800ECBD4 into a temporary string). After the pattern the rest of the chosen sign string is
// matched, a '-' (ctype::widen) is prepended for negatives, and the digits are assigned to units (SGI string assign:
// copy, erase or append with reallocation). eofbit when beg reaches end; failures set err = failbit and return at
// once. All strings are freed through the node allocator / operator delete. The setjmp-style EH cleanup frames GCC
// links into the context chain for each string temporary are stack-only and unlinked; only the normal path is
// expressed.
#include <stdint.h>

#define SDAADDR(off) (0x802613A0u - (off))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);
typedef int32_t (*VFn1)(uint32_t self, int32_t a);
typedef void (*RetFn)(uint32_t ret, uint32_t self);

struct It {
    uint32_t sb;
    uint8_t c, eof, have, pad;
};

struct Str {
    uint32_t begin, end, unused, cap;
};

struct MatchRes {
    It it;
    uint32_t ok;
};

extern "C" {
uint32_t func_80088140(void);                                       // __get_eh_context
uint32_t func_800D4084(uint32_t self, uint32_t other);              // locale copy ctor
void func_800D40D8(uint32_t self, uint32_t flags);                  // locale::~locale
uint32_t func_800D41D4(uint32_t loc, uint32_t id);                  // use_facet
void func_800AD8E0(uint32_t str);                                   // string init
void func_800ADEB0(uint32_t str, uint32_t n);                       // reserve
void func_800ADFB8(uint32_t str, uint32_t pos, int32_t c);          // insert(pos, c)
void func_800AD234(uint32_t str);                                   // throw length_error
uint32_t func_800C6F38(uint32_t n);                                 // operator new
uint32_t func_800AD198(uint32_t n);                                 // node allocator allocate
void func_800C6FC8(uint32_t p);                                     // operator delete
void func_800ACF24(uint32_t p, uint32_t n);                         // node allocator deallocate
uint32_t func_800C9264(uint32_t dst, uint32_t src, uint32_t n);     // memmove
void func_800EC96C(MatchRes *ret, volatile It *beg, volatile It *end, uint32_t lo, uint32_t hi);   // match a string
int func_800ECBD4(volatile It *beg, volatile It *end, volatile uint32_t *out, uint32_t ctype, int32_t dec,
                  uint32_t sep, int32_t gfirst, volatile Str *grouping, volatile uint32_t *valid);   // digits

static inline int32_t sgetc(uint32_t sb) {
    uint32_t g = W(sb);
    if ((int32_t)W(g + 4) > 0)
        return B(W(g));
    uint32_t vt = W(sb + 0xD0);
    return ((VFn0)W(vt + 0x44))(sb + SH(vt + 0x40));
}

static inline void fill(volatile It *it) {
    int32_t c = sgetc(it->sb);
    it->have = 1;
    it->c = (uint8_t)c;
    it->eof = c == -1;
}

static inline void peek_checked(volatile It *it) {   // only when the iterator has a streambuf
    if (it->sb && !it->have)
        fill(it);
}

static inline void peek(volatile It *it) {
    if (!it->have)
        fill(it);
}

static inline int at_end(volatile It *beg, volatile It *end) {
    peek_checked(beg);
    peek_checked(end);
    return beg->eof == end->eof;
}

static inline void advance(volatile It *it) {   // sbumpc
    uint32_t sb = it->sb;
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
    it->have = 0;
}

static inline int is_space(uint32_t ct, uint8_t c) {
    return (W(W(ct + 0x14) + c * 4) & 8) != 0;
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

static inline void assign(uint32_t dst, uint32_t src, uint32_t srcend) {   // SGI string assign from [src, srcend)
    uint32_t d = W(dst);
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
        return;
    }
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
        release(W(dst), W(dst + 0xC));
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

static inline int32_t vcall0(uint32_t f, uint32_t slot) {
    uint32_t vt = W(f + 0xC);
    return ((VFn0)W(vt + slot + 4))(f + SH(vt + slot));
}

static inline void vcallret(uint32_t f, uint32_t slot, uint32_t ret) {
    uint32_t vt = W(f + 0xC);
    ((RetFn)W(vt + slot + 4))(ret, f + SH(vt + slot));
}

uint32_t func_800D90BC(uint32_t ret, uint32_t self, uint32_t begp, uint32_t endp, uint32_t intl, uint32_t ios,
                       uint32_t err, uint32_t units) {
    volatile It beg, end;
    *(volatile uint32_t *)&beg = W(begp);
    ((volatile uint32_t *)&beg)[1] = W(begp + 4);
    *(volatile uint32_t *)&end = W(endp);
    ((volatile uint32_t *)&end)[1] = W(endp + 4);
    func_80088140();
    if (at_end(&beg, &end)) {
        W(err) = W(err) | 2;
        W(ret) = ((volatile uint32_t *)&beg)[0];
        W(ret + 4) = ((volatile uint32_t *)&beg)[1];
        return ret;
    }
    uint32_t loc[1];
    func_800D4084((uint32_t)loc, ios + 0x1C);
    uint32_t mpf = func_800D41D4((uint32_t)loc, SDAADDR(0x7A4C));
    uint32_t mpt = func_800D41D4((uint32_t)loc, SDAADDR(0x7A50));
    uint32_t ct = func_800D41D4((uint32_t)loc, SDAADDR(0x7A58));
    uint32_t mp = intl ? mpt : mpf;
    volatile uint8_t pat[4];
    vcallret(mp, 0x50, (uint32_t)pat);
    volatile Str sneg, spos;   // [0x28] from slot 0x38, [0x48] from slot 0x30
    vcallret(mp, 0x38, (uint32_t)&sneg);
    vcallret(mp, 0x30, (uint32_t)&spos);
    int positive = 1;
    uint32_t showbase = (W(ios) >> 9) & 1;
    volatile Str digits;
    func_800AD8E0((uint32_t)&digits);
    volatile uint32_t inserter[2];
    inserter[1] = (uint32_t)&digits;
    for (int i = 0; i <= 3; i++) {
        switch ((int8_t)pat[i]) {
        case 0:   // none
            if (i == 3) {
                peek(&beg);
                if (is_space(ct, beg.c))
                    goto fail;
                break;
            }
            while (!at_end(&beg, &end)) {
                peek(&beg);
                if (!is_space(ct, beg.c))
                    break;
                advance(&beg);
            }
            break;
        case 1:   // space
            peek(&beg);
            if (!is_space(ct, beg.c))
                goto fail;
            advance(&beg);
            while (!at_end(&beg, &end)) {
                peek(&beg);
                if (!is_space(ct, beg.c))
                    break;
                advance(&beg);
            }
            break;
        case 2: {   // symbol
            volatile Str sym;
            vcallret(mp, 0x28, (uint32_t)&sym);
            MatchRes res;
            volatile It b2, e2;
            *(volatile uint32_t *)&b2 = ((volatile uint32_t *)&beg)[0];
            ((volatile uint32_t *)&b2)[1] = ((volatile uint32_t *)&beg)[1];
            *(volatile uint32_t *)&e2 = ((volatile uint32_t *)&end)[0];
            ((volatile uint32_t *)&e2)[1] = ((volatile uint32_t *)&end)[1];
            func_800EC96C(&res, &b2, &e2, sym.begin, sym.end);
            if (((volatile MatchRes *)&res)->ok == 0 && showbase)
                W(err) = 4;
            ((volatile uint32_t *)&beg)[0] = ((volatile uint32_t *)&res)[0];
            ((volatile uint32_t *)&beg)[1] = ((volatile uint32_t *)&res)[1];
            release(sym.begin, sym.cap);
            break;
        }
        case 3:   // sign
            if (at_end(&beg, &end)) {
                if (spos.end == spos.begin)
                    break;
                if (sneg.end == sneg.begin) {
                    positive = 0;
                    break;
                }
                goto fail;
            }
            if (spos.end == spos.begin) {
                if (sneg.end == sneg.begin)
                    break;
                peek(&beg);
                uint32_t p = sneg.begin;
                uint8_t v = (uint8_t)(B(p) + 1);
                B(p) = v;
                if ((int8_t)beg.c != (int8_t)v)
                    goto fail;
                advance(&beg);
                positive = 0;
                break;
            }
            peek(&beg);
            if (beg.c == B(spos.begin)) {
                advance(&beg);
                break;
            }
            if (sneg.end == sneg.begin)
                break;
            peek(&beg);
            if (beg.c != B(sneg.begin))
                goto fail;
            advance(&beg);
            positive = 0;
            break;
        case 4: {   // value
            int32_t dec = (int8_t)vcall0(mp, 0x10);
            uint32_t sep = (uint32_t)vcall0(mp, 0x40);
            volatile Str grp;
            vcallret(mp, 0x20, (uint32_t)&grp);
            volatile uint32_t valid = 1;
            int32_t gfirst = grp.end != grp.begin ? (int8_t)vcall0(mp, 0x18) : 0;
            volatile It e2;
            *(volatile uint32_t *)&e2 = ((volatile uint32_t *)&end)[0];
            ((volatile uint32_t *)&e2)[1] = ((volatile uint32_t *)&end)[1];
            volatile uint32_t bi[2];
            bi[0] = inserter[0];
            bi[1] = inserter[1];
            int r = func_800ECBD4(&beg, &e2, bi, ct, dec, sep, gfirst, &grp, &valid);
            if (valid == 0)
                W(err) = W(err) | 4;
            if (r == 0) {
                W(err) = 4;
                W(ret) = ((volatile uint32_t *)&beg)[0];
                W(ret + 4) = ((volatile uint32_t *)&beg)[1];
                release(grp.begin, grp.cap);
                goto cleanup;
            }
            release(grp.begin, grp.cap);
            break;
        }
        default:
            break;
        }
    }
    {
        volatile Str *sign = positive ? &spos : &sneg;
        if (sign->end - sign->begin > 1) {
            MatchRes res;
            volatile It b2, e2;
            *(volatile uint32_t *)&b2 = ((volatile uint32_t *)&beg)[0];
            ((volatile uint32_t *)&b2)[1] = ((volatile uint32_t *)&beg)[1];
            *(volatile uint32_t *)&e2 = ((volatile uint32_t *)&end)[0];
            ((volatile uint32_t *)&e2)[1] = ((volatile uint32_t *)&end)[1];
            func_800EC96C(&res, &b2, &e2, sign->begin + 1, sign->end);
            ((volatile uint32_t *)&beg)[0] = ((volatile uint32_t *)&res)[0];
            ((volatile uint32_t *)&beg)[1] = ((volatile uint32_t *)&res)[1];
            if (((volatile MatchRes *)&res)->ok == 0)
                W(err) = W(err) | 4;
        }
        if (!(W(err) & 4)) {
            if (!positive) {
                uint32_t vt = W(ct + 0xC);
                int8_t minus = (int8_t)((VFn1)W(vt + 0x34))(ct + SH(vt + 0x30), 0x2D);
                uint32_t b0 = digits.begin;
                if (b0 != digits.end) {
                    func_800ADFB8((uint32_t)&digits, b0, minus);
                } else {
                    volatile uint8_t ch = (uint8_t)minus;
                    if (b0 + 1 == digits.cap) {
                        uint32_t size = b0 - digits.begin;
                        func_800ADEB0((uint32_t)&digits, size + (size >= 1 ? size : 1));
                    }
                    B(digits.end + 1) = 0;
                    B(digits.end) = ch;
                    digits.end = digits.end + 1;
                }
            }
            if ((uint32_t)&digits != units)
                assign(units, digits.begin, digits.end);
        }
    }
    peek_checked(&beg);
    peek_checked(&end);
    if (beg.eof == end.eof)
        W(err) = W(err) | 2;
    W(ret) = ((volatile uint32_t *)&beg)[0];
    W(ret + 4) = ((volatile uint32_t *)&beg)[1];
    goto cleanup;
fail:
    W(err) = 4;
    W(ret) = ((volatile uint32_t *)&beg)[0];
    W(ret + 4) = ((volatile uint32_t *)&beg)[1];
cleanup:
    release(digits.begin, digits.cap);
    release(spos.begin, spos.cap);
    release(sneg.begin, sneg.cap);
    func_800D40D8((uint32_t)loc, 2);
    return ret;
}
}
