// GNU libstdc++ (GCC 2.95) num_get<char> do_get overloads (0x800DCE14..0x800DD7A8). The integer overloads copy the
// istreambuf_iterator pair {streambuf* +0, cached char +4, at-eof +5, char-valid +6} and forward to the shared
// extractors (0x800E9C48 / 0x800EA2A0 / 0x800EA8F8 / 0x800EC660 / 0x800EBF70). The floating overloads collect the
// characters into a temporary SGI string with 0x800EB484, convert with 0x800DEAB0 / 0x800DEAE8 / 0x800DEB1C, report
// failbit when nothing was accepted and eofbit at the end of input, and free the string. do_get(void*&) reads through
// the unsigned-long extractor. Plus a facet destructor (vtable 0x80191E80 at +0xC). EH cleanup frames are stack-only
// and unlinked; only normal-path effects are expressed.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);
typedef void (*Fwd)(uint32_t ret, uint32_t beg, uint32_t end, uint32_t a, uint32_t b, uint32_t c, uint32_t d);

extern "C" {
uint32_t func_80088140(void);                                       // __get_eh_context
void func_800AD8E0(uint32_t str);                                   // string init
int func_800EB484(uint32_t str, uint32_t beg, uint32_t end, uint32_t ios, int flag);   // collect float chars
void func_800DEAB0(uint32_t str, uint32_t v);                       // convert to float
void func_800DEAE8(uint32_t str, uint32_t v);                       // convert to double
void func_800DEB1C(uint32_t str, uint32_t v);                       // convert to long double
void func_800C6FC8(uint32_t p);                                     // operator delete
void func_800ACF24(uint32_t p, uint32_t n);                         // node allocator deallocate
void func_800D3EFC(uint32_t self, uint32_t flags);                  // facet destructor
void func_800E9C48(uint32_t ret, uint32_t beg, uint32_t end, uint32_t a, uint32_t b, uint32_t c, uint32_t d);
void func_800EA2A0(uint32_t ret, uint32_t beg, uint32_t end, uint32_t a, uint32_t b, uint32_t c, uint32_t d);
void func_800EA8F8(uint32_t ret, uint32_t beg, uint32_t end, uint32_t a, uint32_t b, uint32_t c, uint32_t d);
void func_800EC660(uint32_t ret, uint32_t beg, uint32_t end, uint32_t a, uint32_t b, uint32_t c, uint32_t d);
void func_800EBF70(uint32_t ret, uint32_t beg, uint32_t end, uint32_t a, uint32_t b, uint32_t c, uint32_t d);

static inline uint32_t forward(Fwd f, uint32_t ret, uint32_t begp, uint32_t endp, uint32_t a, uint32_t b, uint32_t c) {
    volatile uint32_t beg[2], end[2];
    beg[0] = W(begp);
    beg[1] = W(begp + 4);
    end[0] = W(endp);
    end[1] = W(endp + 4);
    f(ret, (uint32_t)beg, (uint32_t)end, a, b, c, 0);
    return ret;
}

uint32_t func_800DCE14(uint32_t ret, uint32_t self, uint32_t b, uint32_t e, uint32_t ios, uint32_t err, uint32_t v) {
    return forward(func_800E9C48, ret, b, e, ios, err, v);
}

uint32_t func_800DCE80(uint32_t ret, uint32_t self, uint32_t b, uint32_t e, uint32_t ios, uint32_t err, uint32_t v) {
    return forward(func_800EA2A0, ret, b, e, ios, err, v);
}

uint32_t func_800DCEEC(uint32_t ret, uint32_t self, uint32_t b, uint32_t e, uint32_t ios, uint32_t err, uint32_t v) {
    return forward(func_800EA8F8, ret, b, e, ios, err, v);
}

uint32_t func_800DCF58(uint32_t ret, uint32_t self, uint32_t b, uint32_t e, uint32_t ios, uint32_t err, uint32_t v) {
    return forward(func_800EC660, ret, b, e, ios, err, v);
}

uint32_t func_800DCFC4(uint32_t ret, uint32_t self, uint32_t b, uint32_t e, uint32_t ios, uint32_t err, uint32_t v) {
    return forward(func_800EBF70, ret, b, e, ios, err, v);
}

static inline void fill(volatile uint8_t *it) {
    uint32_t sb = *(volatile uint32_t *)it;
    if (sb == 0 || it[6])
        return;
    uint32_t g = W(sb);
    int32_t c;
    if ((int32_t)W(g + 4) > 0) {
        c = B(W(g));
    } else {
        uint32_t vt = W(sb + 0xD0);
        c = ((VFn0)W(vt + 0x44))(sb + SH(vt + 0x40));
    }
    it[6] = 1;
    it[4] = (uint8_t)c;
    it[5] = c == -1;
}

typedef void (*ConvFn)(uint32_t str, uint32_t v);

static inline uint32_t get_float(ConvFn conv, uint32_t ret, uint32_t begp, uint32_t endp, uint32_t ios, uint32_t err,
                                 uint32_t v) {
    volatile uint32_t beg[2], end[2];
    beg[0] = W(begp);
    beg[1] = W(begp + 4);
    end[0] = W(endp);
    end[1] = W(endp + 4);
    func_80088140();
    volatile uint32_t str[4];
    func_800AD8E0((uint32_t)str);
    int ok = func_800EB484((uint32_t)str, (uint32_t)beg, (uint32_t)end, ios, 0);
    conv((uint32_t)str, v);
    W(err) = ok ? 0 : 4;
    fill((volatile uint8_t *)beg);
    fill((volatile uint8_t *)end);
    if (((volatile uint8_t *)beg)[5] == ((volatile uint8_t *)end)[5])
        W(err) = W(err) | 2;
    W(ret) = beg[0];
    W(ret + 4) = beg[1];
    uint32_t p = str[0], n = str[3] - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
    return ret;
}

uint32_t func_800DD030(uint32_t ret, uint32_t self, uint32_t b, uint32_t e, uint32_t ios, uint32_t err, uint32_t v) {
    return get_float(func_800DEAB0, ret, b, e, ios, err, v);
}

uint32_t func_800DD268(uint32_t ret, uint32_t self, uint32_t b, uint32_t e, uint32_t ios, uint32_t err, uint32_t v) {
    return get_float(func_800DEAE8, ret, b, e, ios, err, v);
}

uint32_t func_800DD4A0(uint32_t ret, uint32_t self, uint32_t b, uint32_t e, uint32_t ios, uint32_t err, uint32_t v) {
    return get_float(func_800DEB1C, ret, b, e, ios, err, v);
}

uint32_t func_800DD6D8(uint32_t ret, uint32_t self, uint32_t begp, uint32_t endp, uint32_t ios, uint32_t err,
                       uint32_t v) {   // do_get(void*&)
    volatile uint32_t res[2], beg[2], end[2], tmp[2];
    beg[0] = W(begp);
    beg[1] = W(begp + 4);
    end[0] = W(endp);
    end[1] = W(endp + 4);
    func_800EBF70((uint32_t)res, (uint32_t)beg, (uint32_t)end, ios, err, (uint32_t)tmp, 0);
    if (!(W(err) & 4))
        W(v) = tmp[1];
    W(ret) = res[0];
    W(ret + 4) = res[1];
    return ret;
}

void func_800DD778(uint32_t self, uint32_t flags) {
    W(self + 0xC) = 0x80191E80u;
    func_800D3EFC(self, flags);
}
}
