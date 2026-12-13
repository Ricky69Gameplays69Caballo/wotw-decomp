// GNU libstdc++ basic_filebuf<char> (layout as in libstdcxx_filebuf1.cpp / 4.cpp; put-area record at +4 {cur +0,
// avail +8, base +0x10, avail-copy +0x14}; one-byte pushback buffer at +0x133..+0x134 with its end marker +0x12C):
// 0x800D5198 enter write mode, 0x800D5270 write error, 0x800D547C flush pending shift state (codecvt::unshift),
// 0x800D56DC showmanyc, 0x800D5798 uflow thunk, 0x800D57B8 pbackfail, 0x800D5938 setbuf.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*UnshiftFn)(uint32_t self, uint32_t state, uint32_t to, uint32_t to_end, uint32_t *to_next);

extern "C" {
int func_800D4A34(uint32_t self);                                  // allocate default buffers
int func_800D45FC(uint32_t file, uint32_t buf, int32_t n);         // basic_file write-all
int32_t func_800D4670(uint32_t file, int32_t off, int dir);        // basic_file seekoff
int32_t func_800D4478(uint32_t file);                              // basic_file size
int32_t func_800D4714(uint32_t self);                              // underflow
int func_800D4918(uint32_t self, uint32_t buf, int32_t size);      // allocate buffers

int func_800D5198(uint32_t self) {   // enter write mode
    if (B(self + 0xD4 + 0xC) && (W(self + 0xD4 + 8) & 0x10) && !B(self + 0xE7) && !B(self + 0xE9)) {
        if (W(self + 0xEC) == 0 && !func_800D4A34(self))
            return 0;
        if (W(self + 0xDC) & 1)
            W(self + 0x104) = 0;
        uint32_t ext = W(self + 0xEC);
        uint32_t n = W(self + 0xF0) - 1 - ext;
        uint32_t p = W(self + 4);
        W(p + 8) = n;
        W(p + 0x10) = ext;
        W(p) = ext;
        W(p + 0x14) = n;
        B(self + 0xE8) = 1;
        return 1;
    }
    return 0;
}

int32_t func_800D5270(uint32_t self) {   // write failed: enter eof state, drop the put area
    uint32_t p = W(self + 4);
    B(self + 0xE7) = 0;
    B(self + 0xE9) = 1;
    B(self + 0xE8) = 0;
    W(p + 8) = 0;
    W(p + 0x10) = 0;
    W(p) = 0;
    W(p + 0x14) = 0;
    return -1;
}

int func_800D547C(uint32_t self) {   // write out any shift sequence pending in the conversion state
    if (!B(self + 0xE8) || B(self + 0xE4))
        return 1;
    for (;;) {
        uint32_t cvt = W(self + 0x120);
        uint32_t vt = W(cvt + 0xC);
        uint32_t to_next = W(self + 0xF4);
        int32_t r = ((UnshiftFn)W(vt + 0x24))(cvt + SH(vt + 0x20), self + 0x104, W(self + 0xF4), W(self + 0xF8),
                                              &to_next);
        if (r == 3)
            return 1;
        uint32_t ib = W(self + 0xF4);
        if (to_next == ib && r == 0)
            return 1;
        if (r == 2)
            return 0;
        if (!func_800D45FC(self + 0xD4, ib, (int32_t)(to_next - ib)))
            return 0;
        if (r != 1)
            return 1;
    }
}

int32_t func_800D56DC(uint32_t self) {   // showmanyc
    uint32_t file = self + 0xD4;
    if (!B(file + 0xC) || (W(self + 0xE8) & 0xFFFF0000u))
        return -1;
    if (B(self + 0xEA))
        return (int32_t)W(W(self) + 4);
    if (!B(self + 0xE4))
        return 0;
    int32_t pos = func_800D4670(file, 0, 2);
    int32_t size = func_800D4478(file);
    int32_t r = 0;
    if (pos >= 0 && size > pos)
        r = size - pos;
    return r;
}

int32_t func_800D5798(uint32_t self) {   // uflow-style thunk to underflow
    return func_800D4714(self);
}

int32_t func_800D57B8(uint32_t self, int32_t c) {   // pbackfail
    if (!B(self + 0xE7))
        return -1;
    uint32_t g = W(self);
    uint32_t cur = W(g);
    if (cur != W(g + 0x10)) {
        int ok = 0;
        if (c == -1 || (uint8_t)c == B(cur - 1) || W(self + 0x10C) == 0)
            ok = 1;
        if (ok) {
            uint32_t r = W(self);
            W(r) = W(r) - 1;
            W(r + 0x14) = W(r + 0x14) - 1;
            W(r + 4) = W(r + 4) + 1;
            if (c == -1 || (uint8_t)c == B(W(W(self))))
                return B(W(W(self)));
            B(W(W(self))) = (uint8_t)c;
            return c;
        }
    }
    if (c == -1)
        return -1;
    if (B(self + 0xEA)) {
        if (W(g + 0x10) == self + 0x12C)
            return -1;
        uint32_t p = W(g) + W(g + 4) - 1;
        uint32_t n = self + 0x134 - p;
        W(g + 0x10) = p;
        W(g + 4) = n;
        W(g) = p;
        W(g + 0x14) = n;
    } else {
        uint32_t r = W(self);
        W(self + 0x114) = W(r + 0x10);
        W(self + 0x118) = W(r);
        W(self + 0x11C) = W(r) + W(r + 4);
        W(r + 4) = 1;
        W(r + 0x10) = self + 0x133;
        W(r) = self + 0x133;
        W(r + 0x14) = 1;
        B(self + 0xEA) = 1;
    }
    B(W(W(self))) = (uint8_t)c;
    return c;
}

uint32_t func_800D5938(uint32_t self, uint32_t buf, int32_t n) {   // setbuf
    if (!B(self + 0xE7) && !(W(self + 0xE8) & 0xFFFF0000u) && W(self + 0xEC) == 0) {
        if (buf == 0) {
            if (n == 0)
                func_800D4918(self, 0, 1);
        } else if (n > 0) {
            func_800D4918(self, buf, n);
        }
    }
    return self;
}
}
