// GNU libstdc++ (GCC 2.95) time_get<char> / time_put<char> members (0x800E0C10..0x800E1738). istreambuf_iterator by
// value {streambuf* +0, char +4, eof +5, valid +6}; the time facet's name tables start at +0x14.
// 0x800E0C10 / 0x800E0DC4: match the input against a list of names held at +0x294/+0x298 or +0x2A4/+0x2A8 through
//   0x800E632C (the first reports failbit unless the match ran to the list end, the second sets eofbit only on failure;
//   both return the unadvanced begin copy, as this libstdc++ does);
// 0x800E0F7C / 0x800E111C: date / time readers through 0x800E6BB4 / 0x800E6C30 (failbit and possibly eofbit on failure);
// 0x800E12BC: do_get_year (failbit|eofbit at end of input, else read the year through 0x800E624C and rebase by 1900);
// 0x800E1580: time_put::do_put -- format one conversion into a stack buffer with 0x800DFDAC and write it through the
//   ostreambuf_iterator {streambuf* +0, ok +4};
// 0x800E1690 returns 0; 0x800E1698 / 0x800E16E8 destructors (vtables 0x80191DE0 / 0x80191DC0, timepunct member
//   destructor 0x800ED9E4 on +0x14, then the facet base).
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);
typedef int32_t (*VFn1)(uint32_t self, int32_t a);

extern "C" {
uint32_t func_800E632C(uint32_t beg, uint32_t end, uint32_t lo, uint32_t hi, uint32_t names);
int func_800E6BB4(uint32_t beg, uint32_t end, uint32_t names, uint32_t tm);
int func_800E6C30(uint32_t beg, uint32_t end, uint32_t names, uint32_t tm);
int func_800E624C(uint32_t beg, uint32_t end, uint32_t v);
uint32_t func_800DFDAC(uint32_t dst, int32_t conv, int32_t mod, uint32_t tp, uint32_t tm);
void func_800ED9E4(uint32_t self, uint32_t flags);
void func_800D3EFC(uint32_t self, uint32_t flags);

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
    it[4] = (uint8_t)c;
    it[6] = 1;
    it[5] = c == -1;
}

static inline void copy8(volatile uint32_t *d, uint32_t s) {
    d[0] = W(s);
    d[1] = W(s + 4);
}

uint32_t func_800E0C10(uint32_t ret, uint32_t self, uint32_t begp, uint32_t endp, uint32_t ios, uint32_t err) {
    volatile uint32_t b0[2], b[2], e[2], e0[2];
    copy8(b0, begp);
    copy8(b, begp);
    copy8(e, endp);
    copy8(e0, endp);
    uint32_t hi = W(self + 0x298);
    uint32_t r = func_800E632C((uint32_t)b, (uint32_t)e, W(self + 0x294), hi, self + 0x14);
    W(err) = r == hi ? 0 : 4;
    fill((volatile uint8_t *)b0);
    fill((volatile uint8_t *)e0);
    if (((volatile uint8_t *)b0)[5] == ((volatile uint8_t *)e0)[5])
        W(err) = W(err) | 2;
    W(ret) = b0[0];
    W(ret + 4) = b0[1];
    return ret;
}

uint32_t func_800E0DC4(uint32_t ret, uint32_t self, uint32_t begp, uint32_t endp, uint32_t ios, uint32_t err) {
    volatile uint32_t b0[2], b[2], e[2], e0[2];
    copy8(b0, begp);
    copy8(b, begp);
    copy8(e, endp);
    copy8(e0, endp);
    uint32_t hi = W(self + 0x2A8);
    uint32_t r = func_800E632C((uint32_t)b, (uint32_t)e, W(self + 0x2A4), hi, self + 0x14);
    if (r == hi) {
        W(err) = 0;
    } else {
        W(err) = 4;
        fill((volatile uint8_t *)b0);
        fill((volatile uint8_t *)e0);
        if (((volatile uint8_t *)b0)[5] == ((volatile uint8_t *)e0)[5])
            W(err) = W(err) | 2;
    }
    W(ret) = b0[0];
    W(ret + 4) = b0[1];
    return ret;
}

typedef int (*ReadFn)(uint32_t beg, uint32_t end, uint32_t names, uint32_t tm);

static inline uint32_t read_dt(ReadFn f, uint32_t ret, uint32_t self, uint32_t begp, uint32_t endp, uint32_t err,
                               uint32_t tm) {
    volatile uint32_t b[2], e[2];
    copy8(b, begp);
    copy8(e, endp);
    if (f((uint32_t)b, (uint32_t)e, self + 0x14, tm)) {
        W(err) = 0;
    } else {
        W(err) = 4;
        fill((volatile uint8_t *)b);
        fill((volatile uint8_t *)e);
        if (((volatile uint8_t *)b)[5] == ((volatile uint8_t *)e)[5])
            W(err) = W(err) | 2;
    }
    W(ret) = b[0];
    W(ret + 4) = b[1];
    return ret;
}

uint32_t func_800E0F7C(uint32_t ret, uint32_t self, uint32_t b, uint32_t e, uint32_t ios, uint32_t err, uint32_t tm) {
    return read_dt(func_800E6BB4, ret, self, b, e, err, tm);
}

uint32_t func_800E111C(uint32_t ret, uint32_t self, uint32_t b, uint32_t e, uint32_t ios, uint32_t err, uint32_t tm) {
    return read_dt(func_800E6C30, ret, self, b, e, err, tm);
}

uint32_t func_800E12BC(uint32_t ret, uint32_t self, uint32_t begp, uint32_t endp, uint32_t ios, uint32_t err,
                       uint32_t tm) {   // do_get_year
    volatile uint32_t b[2], e[2];
    copy8(b, begp);
    copy8(e, endp);
    fill((volatile uint8_t *)b);
    fill((volatile uint8_t *)e);
    if (((volatile uint8_t *)b)[5] == ((volatile uint8_t *)e)[5]) {
        W(err) = 6;
        W(ret) = b[0];
        W(ret + 4) = b[1];
        return ret;
    }
    int ok = func_800E624C((uint32_t)b, (uint32_t)e, tm + 0x14);
    W(tm + 0x14) = W(tm + 0x14) - 0x76C;
    W(err) = ok ? 0 : 4;
    fill((volatile uint8_t *)b);
    fill((volatile uint8_t *)e);
    if (((volatile uint8_t *)b)[5] == ((volatile uint8_t *)e)[5])
        W(err) = W(err) | 2;
    W(ret) = b[0];
    W(ret + 4) = b[1];
    return ret;
}

uint32_t func_800E1580(uint32_t ret, uint32_t self, uint32_t sp, uint32_t ios, uint32_t fill_, uint32_t tm,
                       uint32_t conv, uint32_t mod) {   // time_put::do_put
    uint8_t buf[0x48];
    uint32_t s0 = W(sp), s1 = W(sp + 4);
    uint32_t end = func_800DFDAC((uint32_t)buf, (int32_t)conv, (int32_t)mod, self + 0x14, tm);
    volatile uint32_t s[2];
    s[0] = s0;
    s[1] = s1;
    uint32_t p = (uint32_t)buf;
    for (int32_t n = (int32_t)(end - p); n > 0; n--, p++) {
        uint8_t c = *(volatile uint8_t *)p;
        uint32_t ok = 0;
        if (s[1]) {
            uint32_t sb = s[0];
            uint32_t pr = W(sb + 4);
            int32_t room = (int32_t)W(pr + 8);
            int32_t r;
            if (room > 0) {
                uint32_t cur = W(pr), a2 = W(pr + 0x14);
                W(pr + 8) = (uint32_t)(room - 1);
                W(pr) = cur + 1;
                W(pr + 0x14) = a2 - 1;
                B(cur) = c;
                r = c;
            } else {
                uint32_t vt = W(sb + 0xD0);
                r = ((VFn1)W(vt + 0x6C))(sb + SH(vt + 0x68), c);
            }
            if (r != -1)
                ok = 1;
        }
        s[1] = ok;
    }
    W(ret) = s[0];
    W(ret + 4) = s[1];
    return ret;
}

int32_t func_800E1690(void) {
    return 0;
}

void func_800E1698(uint32_t self, uint32_t flags) {
    W(self + 0xC) = 0x80191DE0u;
    func_800ED9E4(self + 0x14, 2);
    func_800D3EFC(self, flags);
}

void func_800E16E8(uint32_t self, uint32_t flags) {
    W(self + 0xC) = 0x80191DC0u;
    func_800ED9E4(self + 0x14, 2);
    func_800D3EFC(self, flags);
}
}
