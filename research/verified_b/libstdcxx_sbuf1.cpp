// GNU libstdc++ (GCC 2.95) basic_streambuf<char> (0x800D72B0..0x800D7A58). Layout: get-area record pointer +0 (own
// record at +8: {cur +0, avail +4, base +0x10, avail-copy +0x14}), put-area record pointer +4 (own record at +0x68:
// {cur +0, avail +8, base +0x10, avail-copy +0x14}), locale +0xC8, vtable +0xD0 (thunk slots: underflow +0x40,
// uflow +0x48, overflow +0x68, imbue +0x70). Constructor (external records or its own, emptied), the trivial default
// virtuals, xsgetn / uflow / xsputn, a fill-n-chars helper, and pubimbue. EH cleanup frames registered by GCC around
// member construction / temporaries are stack-only and unlinked before returning; only the normal path is expressed.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);
typedef int32_t (*VFn1)(uint32_t self, int32_t a);

extern "C" {
uint32_t func_80088140(void);                                    // __get_eh_context
uint32_t func_800D4028(uint32_t self);                           // locale::locale()
uint32_t func_800D4084(uint32_t self, uint32_t other);           // locale copy ctor
uint32_t func_800D4130(uint32_t self, uint32_t other);           // locale::operator=
void func_800D40D8(uint32_t self, uint32_t flags);               // locale::~locale
void *func_800827D0(uint32_t dst, uint32_t src, uint32_t n);     // memcpy
void *func_80082874(uint32_t dst, int c, uint32_t n);            // memset

static inline int32_t vcall0(uint32_t self, uint32_t slot) {
    uint32_t vt = W(self + 0xD0);
    return ((VFn0)W(vt + slot + 4))(self + SH(vt + slot));
}

static inline int32_t vcall1(uint32_t self, uint32_t slot, int32_t a) {
    uint32_t vt = W(self + 0xD0);
    return ((VFn1)W(vt + slot + 4))(self + SH(vt + slot), a);
}

uint32_t func_800D72B0(uint32_t self, uint32_t grec, uint32_t prec) {   // basic_streambuf<char>::basic_streambuf
    func_80088140();
    W(self + 0xD0) = 0x80192018u;
    W(self) = grec;
    if (grec == 0)
        W(self) = self + 8;
    W(self + 4) = prec;
    if (prec == 0)
        W(self + 4) = self + 0x68;
    func_800D4028(self + 0xC8);
    uint32_t g = W(self);
    if (g == self + 8) {
        W(g + 0x10) = 0;
        W(self + 8) = 0;
        W(g + 4) = 0;
        W(g + 0x14) = 0;
    }
    uint32_t p = W(self + 4);
    if (p == self + 0x68) {
        W(p + 0x10) = 0;
        W(self + 0x68) = 0;
        W(p + 8) = 0;
        W(p + 0x14) = 0;
    }
    return self;
}

void func_800D75EC(void) {   // default imbue
}

void func_800D75F0(void) {   // default setbuf-style no-op
}

uint32_t func_800D75F4(uint32_t ret) {   // default seekoff: invalid position
    W(ret) = 0xFFFFFFFFu;
    W(ret + 4) = 0;
    return ret;
}

uint32_t func_800D7608(uint32_t ret) {   // default seekpos: invalid position
    W(ret) = 0xFFFFFFFFu;
    W(ret + 4) = 0;
    return ret;
}

int32_t func_800D761C(void) {   // default sync
    return 0;
}

int32_t func_800D7624(void) {   // default showmanyc
    return 0;
}

int32_t func_800D762C(uint32_t self, uint32_t buf, int32_t n) {   // xsgetn
    int32_t got = 0;
    while (got < n) {
        uint32_t g = W(self);
        uint32_t avail = W(g + 4);
        if ((int32_t)avail > 0) {
            uint32_t rem = (uint32_t)(n - got);
            uint32_t k = avail <= rem ? avail : rem;
            if (k)
                func_800827D0(buf, W(g), k);
            g = W(self);
            got += (int32_t)k;
            buf += k;
            W(g) = W(g) + k;
            W(g + 0x14) = W(g + 0x14) + k;
            W(g + 4) = W(g + 4) - k;
        } else {
            int32_t c = vcall0(self, 0x48);
            if (c == -1)
                break;
            B(buf) = (uint8_t)c;
            got++;
            buf++;
        }
    }
    return got;
}

int32_t func_800D7720(void) {   // default underflow
    return -1;
}

int32_t func_800D7728(uint32_t self) {   // default uflow
    if (vcall0(self, 0x40) == -1)
        return -1;
    uint32_t g = W(self);
    uint32_t cur = W(g);
    uint32_t avail = W(g + 4);
    uint32_t avail2 = W(g + 0x14);
    W(g) = cur + 1;
    W(g + 4) = avail - 1;
    W(g + 0x14) = avail2 - 1;
    return B(cur);
}

int32_t func_800D77A8(void) {   // default pbackfail
    return -1;
}

int32_t func_800D77B0(uint32_t self, uint32_t buf, int32_t n) {   // xsputn
    int32_t put = 0;
    while (put < n) {
        uint32_t p = W(self + 4);
        uint32_t avail = W(p + 8);
        if ((int32_t)avail > 0) {
            uint32_t rem = (uint32_t)(n - put);
            uint32_t k = avail <= rem ? avail : rem;
            if (k)
                func_800827D0(W(p), buf, k);
            p = W(self + 4);
            put += (int32_t)k;
            buf += k;
            W(p) = W(p) + k;
            W(p + 0x14) = W(p + 0x14) + k;
            W(p + 8) = W(p + 8) - k;
        } else {
            if (vcall1(self, 0x68, B(buf)) == -1)
                break;
            put++;
            buf++;
        }
    }
    return put;
}

int32_t func_800D78A4(uint32_t self, uint32_t c, int32_t n) {   // write n copies of c
    int32_t put = 0;
    uint8_t ch = (uint8_t)c;
    while (put < n) {
        uint32_t p = W(self + 4);
        uint32_t avail = W(p + 8);
        if ((int32_t)avail > 0) {
            uint32_t rem = (uint32_t)(n - put);
            uint32_t k = avail <= rem ? avail : rem;
            put += (int32_t)k;
            func_80082874(W(p), (int8_t)ch, k);
            p = W(self + 4);
            W(p) = W(p) + k;
            W(p + 0x14) = W(p + 0x14) + k;
            W(p + 8) = W(p + 8) - k;
        } else {
            if (vcall1(self, 0x68, ch) == -1)
                break;
            put++;
        }
    }
    return put;
}

int32_t func_800D7988(void) {   // default overflow
    return -1;
}

uint32_t func_800D7990(uint32_t ret, uint32_t self, uint32_t loc) {   // pubimbue
    func_80088140();
    vcall1(self, 0x70, (int32_t)loc);
    uint32_t old[1];
    func_800D4084((uint32_t)old, self + 0xC8);
    func_800D4130(self + 0xC8, loc);
    func_800D4084(ret, (uint32_t)old);
    func_800D40D8((uint32_t)old, 2);
    return ret;
}
}
