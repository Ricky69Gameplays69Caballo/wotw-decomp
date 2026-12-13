// GNU libstdc++ (GCC 2.95) money_put<char>::do_put(s, intl, ios, fill, const string& digits) (0x800DAD18).
// ostreambuf_iterator<char> by value {streambuf* +0, ok +4}; each output char goes straight into the put area
// (record at sb+4: cur +0, avail +8, avail-copy +0x14) or through the virtual overflow (vtable sb+0xD0, slot +0x68),
// and a failed write clears ok. Facets from the stream's locale: ctype<char> (SDA -0x7A58: widen slot +0x30, mask
// table +0x14, digit = 4) and moneypunct<char,false/true> (-0x7A4C / -0x7A50, chosen by intl: decimal_point +0x10,
// thousands_sep +0x18, grouping +0x20, curr_symbol +0x28, positive_sign +0x30, negative_sign +0x38, frac_digits
// +0x40, pos_format +0x48, neg_format +0x50). A leading widen('-') in digits selects the negative sign / format; the
// run of digits is copied into a temporary string, grouped through 0x800DD804 when the grouping is non-empty (a
// single group is duplicated first, and the frac_digits count is added to its first byte, as this libstdc++ does),
// then the pattern is emitted -- none / space (with internal padding), symbol (showbase), first sign char, value
// (decimal point placement by frac_digits) -- followed by the rest of the sign and left padding. Right padding comes
// first when neither left (1) nor internal (4) adjustment is set. The setjmp-style EH cleanup frames GCC links into
// the context chain for the string temporaries are stack-only and unlinked; only the normal path is expressed.
#include <stdint.h>

#define SDAADDR(off) (0x802613A0u - (off))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);
typedef int32_t (*VFn1)(uint32_t self, int32_t a);
typedef void (*RetFn)(uint32_t ret, uint32_t self);

struct Str {
    uint32_t begin, end, unused, cap;
};

extern "C" {
uint32_t func_80088140(void);                                       // __get_eh_context
uint32_t func_800D4084(uint32_t self, uint32_t other);              // locale copy ctor
void func_800D40D8(uint32_t self, uint32_t flags);                  // locale::~locale
uint32_t func_800D41D4(uint32_t loc, uint32_t id);                  // use_facet
void func_800AD25C(uint32_t str, uint32_t n);                       // reserve
void func_800ADEB0(uint32_t str, uint32_t n);                       // reserve (growth path)
uint32_t func_800C9264(uint32_t dst, uint32_t src, uint32_t n);     // memmove
void func_800C6FC8(uint32_t p);                                     // operator delete
void func_800ACF24(uint32_t p, uint32_t n);                         // node allocator deallocate
int32_t func_800DD804(uint32_t lo, uint32_t hi, volatile Str *grouping, int32_t sep, int32_t plus, int32_t minus,
                      int32_t zero);                                // insert thousands separators

static inline void put(volatile uint32_t *it, uint8_t c) {
    uint32_t ok = 0;
    if (it[1]) {
        uint32_t sb = it[0];
        uint32_t p = W(sb + 4);
        int32_t n = (int32_t)W(p + 8);
        int32_t r;
        if (n > 0) {
            uint32_t cur = W(p);
            uint32_t a2 = W(p + 0x14);
            W(p + 8) = (uint32_t)(n - 1);
            W(p) = cur + 1;
            W(p + 0x14) = a2 - 1;
            B(cur) = c;
            r = c;
        } else {
            uint32_t vt = W(sb + 0xD0);
            r = ((VFn1)W(vt + 0x6C))(sb + SH(vt + 0x68), c);
        }
        if (r != -1)
            ok = 1;
    }
    it[1] = ok;
}

static inline void put_n(volatile uint32_t *it, uint8_t c, uint32_t n) {
    for (; n != 0; n--)
        put(it, c);
}

static inline void put_range(volatile uint32_t *it, uint32_t lo, int32_t n) {
    for (; n > 0; n--, lo++)
        put(it, B(lo));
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

static inline int32_t vc0(uint32_t f, uint32_t slot) {
    uint32_t vt = W(f + 0xC);
    return ((VFn0)W(vt + slot + 4))(f + SH(vt + slot));
}

static inline int32_t vc1(uint32_t f, uint32_t slot, int32_t a) {
    uint32_t vt = W(f + 0xC);
    return ((VFn1)W(vt + slot + 4))(f + SH(vt + slot), a);
}

static inline void vcr(uint32_t f, uint32_t slot, uint32_t ret) {
    uint32_t vt = W(f + 0xC);
    ((RetFn)W(vt + slot + 4))(ret, f + SH(vt + slot));
}

uint32_t func_800DAD18(uint32_t ret, uint32_t self, uint32_t sp, uint32_t intl, uint32_t ios, uint32_t fill,
                       uint32_t digits) {
    volatile uint32_t s[2];
    s[0] = W(sp);
    s[1] = W(sp + 4);
    volatile uint8_t fillc = (uint8_t)fill;
    func_80088140();
    uint32_t loc[1];
    func_800D4084((uint32_t)loc, ios + 0x1C);
    uint32_t ct = func_800D41D4((uint32_t)loc, SDAADDR(0x7A58));
    uint32_t mpf = func_800D41D4((uint32_t)loc, SDAADDR(0x7A4C));
    uint32_t mpt = func_800D41D4((uint32_t)loc, SDAADDR(0x7A50));
    int8_t minus = (int8_t)vc1(ct, 0x30, '-');
    int8_t plus = (int8_t)vc1(ct, 0x30, '+');
    int8_t space = (int8_t)vc1(ct, 0x30, ' ');
    volatile uint8_t zero = (uint8_t)vc1(ct, 0x30, '0');
    uint32_t mp = intl ? mpt : mpf;
    int8_t dp = (int8_t)vc1(ct, 0x30, (int8_t)vc0(mp, 0x10));
    int8_t sep = (int8_t)vc0(mp, 0x18);
    volatile Str grp, sym, sign, tmp;
    vcr(mp, 0x20, (uint32_t)&grp);
    int32_t frac = vc0(mp, 0x40);
    vcr(mp, 0x28, (uint32_t)&sym);
    uint32_t dbeg = W(digits), dend = W(digits + 4);
    if (dend == dbeg) {
        W(ret) = s[0];
        W(ret + 4) = s[1];
        release(sym.begin, sym.cap);
        release(grp.begin, grp.cap);
        func_800D40D8((uint32_t)loc, 2);
        return ret;
    }
    uint32_t p = dbeg;
    int neg = (int8_t)B(p) == minus;
    if (neg)
        p++;
    vcr(mp, neg ? 0x38 : 0x30, (uint32_t)&sign);
    uint32_t q = p;
    while (q != dend && (W(W(ct + 0x14) + B(q) * 4) & 4))
        q++;
    if (q == p) {
        W(ret) = s[0];
        W(ret + 4) = s[1];
        release(sign.begin, sign.cap);
        release(sym.begin, sym.cap);
        release(grp.begin, grp.cap);
        func_800D40D8((uint32_t)loc, 2);
        return ret;
    }
    tmp.begin = 0;
    tmp.end = 0;
    tmp.cap = 0;
    uint32_t n = q - p;
    func_800AD25C((uint32_t)&tmp, n + 1);
    uint32_t e = tmp.begin;
    if (q != p)
        e = func_800C9264(tmp.begin, p, n) + n;
    tmp.end = e;
    B(e) = 0;
    uint32_t vbeg = p, vend = q;
    uint32_t gsz = grp.end - grp.begin;
    if (gsz != 0) {
        if (gsz == 1) {
            volatile uint8_t c = B(grp.begin);
            if (grp.end + 1 == grp.cap)
                func_800ADEB0((uint32_t)&grp, gsz + 1);
            B(grp.end + 1) = 0;
            B(grp.end) = c;
            grp.end = grp.end + 1;
        }
        uint32_t g0 = grp.begin;
        B(g0) = (uint8_t)(B(g0) + frac);
        int32_t len = func_800DD804(tmp.begin, tmp.end, &grp, sep, plus, minus, 0);
        vbeg = tmp.begin;
        vend = vbeg + len;
    }
    int32_t vlen = (int32_t)(vend - vbeg);
    uint32_t width = W(ios + 0x18);
    uint32_t len = (uint32_t)vlen + (sign.end - sign.begin);
    if (frac != 0)
        len++;
    uint32_t showbase = (W(ios) >> 9) & 1;
    if (showbase)
        len += sym.end - sym.begin;
    volatile uint8_t pat[4];
    if (intl)
        vcr(mpt, neg ? 0x50 : 0x48, (uint32_t)pat);
    else
        vcr(mpf, neg ? 0x50 : 0x48, (uint32_t)pat);
    uint32_t flags = W(ios);
    for (int k = 0; k < 4; k++)
        if (pat[k] == 1)
            len++;
    uint32_t pad = len < width ? width - len : 0;
    uint32_t adj = flags & 7;
    if (pad != 0 && !(flags & 5))
        put_n(s, fillc, pad);
    uint32_t fstart = vend - frac;
    for (int i = 0; i <= 3; i++) {
        switch ((int8_t)pat[i]) {
        case 1:
            put(s, (uint8_t)space);
            // fall through
        case 0:
            if (pad != 0 && adj == 4)
                put_n(s, fillc, pad);
            break;
        case 2:
            if (showbase)
                put_range(s, sym.begin, (int32_t)(sym.end - sym.begin));
            break;
        case 3:
            if (sign.end != sign.begin)
                put(s, B(sign.begin));
            break;
        case 4:
            if (frac == 0) {
                put_range(s, vbeg, vlen);
            } else if (vlen <= frac) {
                put(s, (uint8_t)dp);
                put_range(s, vbeg, vlen);
                put_n(s, zero, (uint32_t)(frac - vlen));
            } else {
                put_range(s, vbeg, (int32_t)(fstart - vbeg));
                put(s, (uint8_t)dp);
                put_range(s, vend - frac, frac);
            }
            break;
        default:
            break;
        }
    }
    if (sign.end - sign.begin > 1)
        put_range(s, sign.begin + 1, (int32_t)(sign.end - (sign.begin + 1)));
    if (!(adj & 6))
        put_n(s, fillc, pad);
    W(ret) = s[0];
    W(ret + 4) = s[1];
    release(tmp.begin, tmp.cap);
    release(sign.begin, sign.cap);
    release(sym.begin, sym.cap);
    release(grp.begin, grp.cap);
    func_800D40D8((uint32_t)loc, 2);
    return ret;
}
}
