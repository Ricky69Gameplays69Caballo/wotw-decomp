// newlib stdio as linked here (0x800E1BD4..0x800E24BC). FILE: _p +0, _r +4, _w +8, _flags u16 +0xC, _bf {_base +0x10,
// _size +0x14}, _lbfsize +0x18, _cookie +0x1C, _seek +0x28, _close +0x2C, _ub {_base +0x30, _size +0x34}, _up +0x38,
// _ur +0x3C, _ubuf +0x40, _nbuf +0x4A, _offset +0x58, _data (struct _reent *) +0x5C; _reent: _errno +0, __sdidinit
// +0x38, __cleanup +0x3C. CHECK_INIT fills _data from _impure_ptr (SDA -0x7ED4) and runs __sinit once. Allocation goes
// through the hooks at SDA -0x7B30 (malloc) / -0x7B2C (free), panicking through OSPanic when unset.
// setvbuf (returns 0 on the buffered path even when it fell back to a 1 KB buffer, as here), fclose (no buffer
// release), fputs / fwrite through __sfvwrite, a byte copy helper, fsetpos (1 on failure), ftell, __srget, ungetc
// (with the _ubuf pushback area and a diagnostic write when it is full) and __swbuf.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

typedef uint32_t (*AllocFn)(uint32_t n);
typedef void (*FreeFn)(uint32_t p);
typedef int32_t (*CloseFn)(uint32_t cookie);
typedef int32_t (*SeekFn)(uint32_t cookie, int32_t off, int whence);

extern "C" {
void func_800C7E20(uint32_t reent);                          // __sinit
int func_800C7CD0(uint32_t fp);                              // fflush
void func_8008AA34(uint32_t file, int line, uint32_t msg, ...);   // OSPanic
int func_800C967C(uint32_t fp, uint32_t uio);                // __sfvwrite
uint32_t func_80082B58(uint32_t s);                          // strlen
int func_800C7EF8(uint32_t fp, int32_t off, int whence);     // fseek
int func_800C8504(uint32_t fp);                              // __srefill
int func_800C99F8(uint32_t fp);                              // __swsetup
int func_800C7868(int fd, uint32_t buf, uint32_t n);         // write

static inline void check_init(uint32_t fp) {
    if (W(fp + 0x5C) == 0)
        W(fp + 0x5C) = SDA(0x7ED4);
    if (W(W(fp + 0x5C) + 0x38) == 0)
        func_800C7E20(W(fp + 0x5C));
}

int func_800E1BD4(uint32_t fp, uint32_t buf, uint32_t mode, int32_t size) {   // setvbuf
    int ret = 0;
    check_init(fp);
    if (mode > 2 || size < 0)
        return -1;
    func_800C7CD0(fp);
    W(fp + 4) = 0;
    W(fp + 0x18) = 0;
    if (H(fp + 0xC) & 0x80) {
        if (SDA(0x7B2C) == 0)
            func_8008AA34(0, 0, 0x800FB338u);
        ((FreeFn)SDA(0x7B2C))(W(fp + 0x10));
    }
    H(fp + 0xC) = (uint16_t)(H(fp + 0xC) & 0xFF7C);
    if (mode != 2) {
        if (buf == 0) {
            if (SDA(0x7B30) == 0)
                func_8008AA34(0, 0, 0x800FB3C4u);
            buf = ((AllocFn)SDA(0x7B30))((uint32_t)size);
            if (buf == 0) {
                ret = -1;
                buf = ((AllocFn)SDA(0x7B30))(0x400);
            }
            if (buf != 0)
                H(fp + 0xC) = (uint16_t)(H(fp + 0xC) | 0x80);
        }
        if (buf != 0) {
            if (mode == 0 || mode == 1) {
                if (mode == 1) {
                    H(fp + 0xC) = (uint16_t)(H(fp + 0xC) | 1);
                    W(fp + 0x18) = buf == 0 ? buf : (uint32_t)-size;
                }
                W(W(fp + 0x5C) + 0x3C) = 0x800C7ED0u;
                W(fp + 0x10) = buf;
                W(fp) = buf;
                W(fp + 0x14) = (uint32_t)size;
            }
            uint16_t f = H(fp + 0xC);
            if (f & 8)
                W(fp + 8) = (f & 3) ? 0 : (uint32_t)size;
            return 0;
        }
    }
    H(fp + 0xC) = (uint16_t)(H(fp + 0xC) | 2);
    W(fp + 0x14) = 1;
    W(fp + 8) = 0;
    W(fp + 0x10) = fp + 0x4A;
    W(fp) = fp + 0x4A;
    return ret;
}

int func_800E1DC4(uint32_t fp) {   // fclose
    if (fp == 0)
        return 0;
    check_init(fp);
    uint16_t f = H(fp + 0xC);
    if (f == 0)
        return 0;
    int r = (f & 8) ? func_800C7CD0(fp) : 0;
    if (W(fp + 0x2C) && ((CloseFn)W(fp + 0x2C))(W(fp + 0x1C)) < 0)
        r = -1;
    H(fp + 0xC) = 0;
    return r;
}

int func_800E1EB8(uint32_t s, uint32_t fp) {   // fputs
    volatile uint32_t iov[2], uio[3];
    iov[0] = s;
    uint32_t n = func_80082B58(s);
    uio[2] = n;
    iov[1] = n;
    uio[0] = (uint32_t)iov;
    uio[1] = 1;
    return func_800C967C(fp, (uint32_t)uio);
}

uint32_t func_800E1F10(uint32_t dst, uint32_t src, int32_t n) {   // byte copy
    for (; n != 0; n--)
        B(dst++) = B(src++);
    return dst;
}

int func_800E201C(uint32_t fp, uint32_t pos) {   // fsetpos
    return func_800C7EF8(fp, (int32_t)W(pos), 0) != 0 ? 1 : 0;
}

int32_t func_800E2054(uint32_t fp) {   // ftell
    check_init(fp);
    if (W(fp + 0x28) == 0) {
        W(W(fp + 0x5C)) = 0x1D;
        return -1;
    }
    func_800C7CD0(fp);
    int32_t pos;
    if (H(fp + 0xC) & 0x1000) {
        pos = (int32_t)W(fp + 0x58);
    } else {
        pos = ((SeekFn)W(fp + 0x28))(W(fp + 0x1C), 0, 1);
        if (pos == -1)
            return -1;
    }
    uint16_t f = H(fp + 0xC);
    if (f & 4) {
        pos -= (int32_t)W(fp + 4);
        if (W(fp + 0x30))
            pos -= (int32_t)W(fp + 0x3C);
    } else if ((f & 8) && W(fp)) {
        pos += (int32_t)(W(fp) - W(fp + 0x10));
    }
    return pos;
}

uint32_t func_800E2154(uint32_t buf, uint32_t size, uint32_t count, uint32_t fp) {   // fwrite
    uint32_t n = count * size;
    volatile uint32_t iov[2], uio[3];
    iov[0] = buf;
    iov[1] = n;
    uio[0] = (uint32_t)iov;
    uio[1] = 1;
    uio[2] = n;
    if (func_800C967C(fp, (uint32_t)uio))
        return (n - uio[2]) / size;
    return count;
}

int func_800E21C8(uint32_t fp) {   // __srget
    if (func_800C8504(fp))
        return -1;
    W(fp + 4) = W(fp + 4) - 1;
    uint32_t p = W(fp);
    int c = B(p);
    W(fp) = p + 1;
    return c;
}

int func_800E2220(int c, uint32_t fp) {   // ungetc
    if (c == -1)
        return -1;
    check_init(fp);
    uint16_t f = H(fp + 0xC);
    H(fp + 0xC) = (uint16_t)(f & ~0x20);
    if (!(f & 4)) {
        if (!(f & 0x10))
            return -1;
        if (f & 8) {
            if (func_800C7CD0(fp))
                return -1;
            uint16_t g = H(fp + 0xC);
            W(fp + 0x18) = 0;
            W(fp + 8) = 0;
            H(fp + 0xC) = (uint16_t)(g & ~8);
        }
        H(fp + 0xC) = (uint16_t)(H(fp + 0xC) | 4);
    }
    uint8_t ch = (uint8_t)c;
    if (W(fp + 0x30)) {
        if ((int32_t)W(fp + 4) >= (int32_t)W(fp + 0x34)) {
            func_800C7868(1, 0x800FB454u, 0x44);
            return -1;
        }
        uint32_t p = W(fp);
        W(fp) = p - 1;
        B(p - 1) = ch;
        W(fp + 4) = W(fp + 4) + 1;
        return ch;
    }
    uint32_t base = W(fp + 0x10);
    if (base) {
        uint32_t p = W(fp);
        if (p > base && B(p - 1) == ch) {
            W(fp) = p - 1;
            W(fp + 4) = W(fp + 4) + 1;
            return ch;
        }
    }
    uint32_t r = W(fp + 4), p = W(fp);
    W(fp + 4) = 1;
    W(fp + 0x3C) = r;
    W(fp + 0x38) = p;
    W(fp + 0x30) = fp + 0x40;
    W(fp + 0x34) = 10;
    W(fp) = fp + 0x49;
    B(fp + 0x49) = ch;
    return ch;
}

int func_800E23A4(int c, uint32_t fp) {   // __swbuf
    check_init(fp);
    W(fp + 8) = W(fp + 0x18);
    if (!(H(fp + 0xC) & 8) || W(fp + 0x10) == 0) {
        if (func_800C99F8(fp))
            return -1;
    }
    uint8_t ch = (uint8_t)c;
    int32_t n = (int32_t)(W(fp) - W(fp + 0x10));
    if (n >= (int32_t)W(fp + 0x14)) {
        if (func_800C7CD0(fp))
            return -1;
        n = 0;
    }
    W(fp + 8) = W(fp + 8) - 1;
    uint32_t p = W(fp);
    B(p) = ch;
    W(fp) = p + 1;
    if (++n == (int32_t)W(fp + 0x14) || ((H(fp + 0xC) & 1) && ch == '\n')) {
        if (func_800C7CD0(fp))
            return -1;
    }
    return ch;
}
}
