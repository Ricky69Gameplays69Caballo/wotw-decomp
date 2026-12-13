// GNU libstdc++ basic_filebuf<char> pieces at 0x800D4714..0x800D4B5C. Layout used here: +0 pointer to the get-area
// record {cur +0, avail +4, base +0x10, avail-copy +0x14}; basic_file at +0xD4 (open-mode +0xDC, is-open +0xE0,
// is-regular +0xE2); flags +0xE5 (mmap allowed), +0xE6 (owns ext buffer), +0xE7 (reading), +0xE8/+0xE9 (writing /
// at-eof halfword), +0xEA (pushback active); external buffer +0xEC, ext-end +0xF0, internal buffer +0xF4, int-end +0xF8,
// +0xFC/+0x100/+0x104/+0x108 get pointers, mmap base +0x10C / length +0x110, saved pushback get area +0x114/+0x118/
// +0x11C, codecvt facet +0x120 (vtable at +0xC: encoding slot +0x28, max_length slot +0x40). Default buffer size SDA
// -0x7A38.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*Fn)(uint32_t self);

extern "C" {
uint32_t func_800C7088(uint32_t n);                               // malloc
void func_800C9198(uint32_t p);                                   // free
int32_t func_800D4478(uint32_t file);                             // basic_file size
int32_t func_800D4670(uint32_t file, int32_t off, int dir);       // basic_file seekoff
uint32_t func_800D4708(uint32_t file, uint32_t off, uint32_t len);   // basic_file mmap (stub returning 0)
void func_800D4710(uint32_t file, uint32_t p, uint32_t len);      // basic_file munmap (no-op)
int func_800D4A68(uint32_t self);                                 // switch to read mode
int32_t func_800D4BB4(uint32_t self);                             // read-buffer refill
void func_800D48C0(uint32_t self);                                // free buffers
int func_800D4918(uint32_t self, uint32_t buf, int32_t size);     // allocate buffers

static inline int32_t cvt_call(uint32_t cvt, uint32_t slot) {
    uint32_t vt = W(cvt + 0xC);
    return ((Fn)W(vt + slot + 4))(cvt + SH(vt + slot));
}

int32_t func_800D4714(uint32_t self) {   // basic_filebuf<char>::underflow
    if (!B(self + 0xE7)) {
        if (!func_800D4A68(self))
            return -1;
    } else if (B(self + 0xEA)) {
        uint32_t base = W(self + 0x118);
        uint32_t n = W(self + 0x11C) - base;
        uint32_t g = W(self);
        W(g + 4) = n;
        W(g + 0x10) = W(self + 0x114);
        W(g) = base;
        W(g + 0x14) = n;
        B(self + 0xEA) = 0;
        g = W(self);
        uint32_t cur = W(g);
        if (cur != cur + W(g + 4))
            return B(cur);
    }
    uint32_t file = self + 0xD4;
    if (B(file + 0xE) && B(self + 0xE5)) {
        if (W(self + 0x10C))
            func_800D4710(file, W(self + 0x10C), W(self + 0x110));
        W(self + 0x110) = 0;
        W(self + 0x10C) = 0;
        int32_t pos = func_800D4670(file, 0, 2);
        int32_t size = func_800D4478(file);
        if (size > 0 && pos >= 0 && pos < size) {
            uint32_t bs = SDA(0x7A38);
            uint32_t base = ((uint32_t)pos / bs) * bs;
            uint32_t len = (uint32_t)size - base;
            pos -= (int32_t)base;
            W(self + 0x110) = len;
            if (len > 0x100000)
                W(self + 0x110) = 0x100000;
            uint32_t m = func_800D4708(file, base, W(self + 0x110));
            W(self + 0x10C) = m;
            if (m) {
                uint32_t cur = m + pos;
                uint32_t avail = m + W(self + 0x110) - cur;
                uint32_t g = W(self);
                W(g + 0x10) = m;
                W(g + 4) = avail;
                W(g) = cur;
                W(g + 0x14) = avail;
                return B(W(W(self)));
            }
        } else {
            W(self + 0x110) = 0;
            W(self + 0x10C) = 0;
        }
    }
    return func_800D4BB4(self);
}

void func_800D4B0C(uint32_t self) {   // drop the mmap window and leave read mode
    if (W(self + 0x10C))
        func_800D4710(self + 0xD4, W(self + 0x10C), W(self + 0x110));
    W(self + 0x10C) = 0;
    B(self + 0xE7) = 0;
}

void func_800D48C0(uint32_t self) {   // free the external / internal buffers
    if (B(self + 0xE6))
        func_800C9198(W(self + 0xEC));
    func_800C9198(W(self + 0xF4));
    W(self + 0xF8) = 0;
    W(self + 0xEC) = 0;
    W(self + 0xF0) = 0;
    W(self + 0xF4) = 0;
}

int func_800D4918(uint32_t self, uint32_t buf, int32_t size) {   // _M_allocate_buffers
    int own;
    if (buf == 0) {
        uint32_t p = func_800C7088((uint32_t)size);
        W(self + 0xEC) = p;
        if (!p)
            return 0;
        own = 1;
    } else {
        own = 0;
        W(self + 0xEC) = buf;
    }
    B(self + 0xE6) = (uint8_t)own;
    int32_t enc = cvt_call(W(self + 0x120), 0x28);
    int32_t m = enc >= 1 ? enc : 1;
    int32_t want = size * m;
    int32_t ml = cvt_call(W(self + 0x120), 0x40);
    int32_t n = want >= ml ? want : ml;
    uint32_t ib = func_800C7088((uint32_t)n);
    W(self + 0xF4) = ib;
    if (ib) {
        W(self + 0xF8) = ib + n;
        W(self + 0xF0) = W(self + 0xEC) + size;
        return 1;
    }
    func_800D48C0(self);
    return 0;
}
}
