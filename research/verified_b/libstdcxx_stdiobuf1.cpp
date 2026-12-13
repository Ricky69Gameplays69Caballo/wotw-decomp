// GNU libstdc++ (GCC 2.95) stdio_filebuf-style streambuf over a newlib FILE* at +0xD4 (FILE: _p +0, _r +4, _w +8,
// _flags u16 +0xC, _file s16 +0xE, _lbfsize +0x18): destructor (fflush, then ~basic_streambuf), setbuf (setvbuf:
// full buffering with a buffer, unbuffered for (0, 0)), seekoff / seekpos (fseek + fgetpos / fsetpos; fpos {off, state}
// through the hidden result pointer), sync, showmanyc, underflow / uflow (getc, underflow pushes the char back),
// pbackfail, the eof-returning default and overflow (putc semantics, flush on eof).
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
int func_800C7CD0(uint32_t f);                                    // fflush
void func_800D725C(uint32_t self, uint32_t flags);                // ~basic_streambuf
int func_800E1BD4(uint32_t f, uint32_t buf, int mode, uint32_t n);   // setvbuf
int func_800C7EF8(uint32_t f, int32_t off, int whence);           // fseek
int func_800E1E7C(uint32_t f, uint32_t *pos);                     // fgetpos
int func_800E201C(uint32_t f, uint32_t *pos);                     // fsetpos
int32_t func_800D43F0(int fd);                                    // regular-file size
int32_t func_800E2054(uint32_t f);                                // ftell
int func_800E21C8(uint32_t f);                                    // __srget
int func_800E2220(int c, uint32_t f);                             // ungetc
int func_800E23A4(int c, uint32_t f);                             // __swbuf

void func_800D7C40(uint32_t self, uint32_t flags) {
    W(self + 0xD0) = 0x80192198u;
    func_800C7CD0(W(self + 0xD4));
    func_800D725C(self, flags);
}

uint32_t func_800D7C8C(uint32_t self, uint32_t buf, uint32_t n) {   // setbuf
    int mode = 0;
    if (buf == 0)
        mode = n == 0 ? 2 : 0;
    func_800E1BD4(W(self + 0xD4), buf, mode, n);
    return self;
}

uint32_t func_800D7CDC(uint32_t ret, uint32_t self, int32_t off, int dir) {   // seekoff
    int whence;
    switch (dir) {
    case 1: whence = 0; break;
    case 2: whence = 1; break;
    case 4: whence = 2; break;
    default: goto fail;
    }
    if (func_800C7EF8(W(self + 0xD4), off, whence) == 0) {
        uint32_t pos[1];
        func_800E1E7C(W(self + 0xD4), pos);
        W(ret + 4) = 0;
        W(ret) = pos[0];
        return ret;
    }
fail:
    W(ret) = 0xFFFFFFFFu;
    W(ret + 4) = 0;
    return ret;
}

uint32_t func_800D7D84(uint32_t ret, uint32_t self, uint32_t fpos) {   // seekpos
    uint32_t pos[1];
    pos[0] = W(fpos);
    if (func_800E201C(W(self + 0xD4), pos) == 0) {
        W(ret) = W(fpos);
        W(ret + 4) = W(fpos + 4);
    } else {
        W(ret) = 0xFFFFFFFFu;
        W(ret + 4) = 0;
    }
    return ret;
}

int32_t func_800D7DF0(uint32_t self) {   // sync
    return func_800C7CD0(W(self + 0xD4)) == 0 ? 0 : -1;
}

int32_t func_800D7E54(uint32_t self) {   // showmanyc
    uint32_t f = W(self + 0xD4);
    if (H(f + 0xC) & 0x20)
        return -1;
    int32_t size = func_800D43F0(SH(f + 0xE));
    int32_t pos = func_800E2054(W(self + 0xD4));
    int32_t r = 0;
    if (pos >= 0 && size > pos)
        r = size - pos;
    return r;
}

static inline int getc_(uint32_t self) {
    uint32_t f = W(self + 0xD4);
    int32_t r = (int32_t)W(f + 4) - 1;
    W(f + 4) = (uint32_t)r;
    if (r < 0)
        return func_800E21C8(W(self + 0xD4));
    f = W(self + 0xD4);
    uint32_t p = W(f);
    int c = B(p);
    W(f) = p + 1;
    return c;
}

int32_t func_800D7EC0(uint32_t self) {   // underflow
    int c = getc_(self);
    if (c == -1)
        return -1;
    func_800E2220(c, W(self + 0xD4));
    return c;
}

int32_t func_800D7F44(uint32_t self) {   // uflow
    int c = getc_(self);
    return c == -1 ? -1 : c;
}

int32_t func_800D7FAC(uint32_t self, int32_t c) {   // pbackfail
    if (c == -1) {
        uint32_t g = W(self);
        uint32_t cur = W(g);
        if (W(g + 0x10) < cur) {
            uint32_t a2 = W(g + 0x14), a = W(g + 4);
            W(g) = cur - 1;
            W(g + 0x14) = a2 - 1;
            W(g + 4) = a + 1;
            return 0;
        }
        return -1;
    }
    int r = func_800E2220(c, W(self + 0xD4));
    return r == -1 ? -1 : r;
}

int32_t func_800D805C(void) {
    return -1;
}

int32_t func_800D8064(uint32_t self, int32_t c) {   // overflow
    if (c == -1) {
        uint32_t p = W(self + 4);
        int32_t n = (int32_t)(W(p) - W(p + 0x10));
        if (n == 0)
            return 0;
        func_800C7CD0(W(self + 0xD4));
        p = W(self + 4);
        if ((int32_t)(W(p) - W(p + 0x10)) >= n)
            return -1;
        return 0;
    }
    uint32_t f = W(self + 0xD4);
    int32_t w = (int32_t)W(f + 8) - 1;
    W(f + 8) = (uint32_t)w;
    int r;
    if (w < 0) {
        f = W(self + 0xD4);
        if ((int32_t)W(f + 8) >= (int32_t)W(f + 0x18)) {
            B(W(f)) = (uint8_t)c;
            f = W(self + 0xD4);
            uint32_t p = W(f);
            int ch = B(p);
            if (ch != '\n') {
                W(f) = p + 1;
                r = ch;
            } else {
                r = func_800E23A4(10, f);
            }
        } else {
            r = func_800E23A4(c, f);
        }
    } else {
        f = W(self + 0xD4);
        B(W(f)) = (uint8_t)c;
        f = W(self + 0xD4);
        uint32_t p = W(f);
        r = B(p);
        W(f) = p + 1;
    }
    return r == -1 ? -1 : r;
}
}
