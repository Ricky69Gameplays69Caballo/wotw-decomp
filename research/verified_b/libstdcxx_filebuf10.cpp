// GNU libstdc++ basic_filebuf<char> seeking (layout as in libstdcxx_filebuf6.cpp). Results are fpos records
// {offset +0, state +4} returned through the hidden pointer in r3; directions beg 1 / cur 2 / end 4.
// 0x800D5AC8 seekoff: plain repositioning for beg / end or when writing; "tell" while reading works out how far the
// file position is ahead of the get pointer -- inside an mmap window, from the codecvt width (adding one per '\n'
// in text mode), or, for variable-width encodings, by re-converting the consumed bytes (codecvt::length, then
// codecvt::in into a scratch new[] buffer that is compared with what the get area holds). GCC 2.95 registers that
// scratch buffer on the EH cleanup chain (__get_eh_context()+4) and unlinks it before delete[]; only the normal
// path is expressed here.
// 0x800D60D0 seekpos: absolute seek to an fpos, restoring its conversion state.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*LenFn)(uint32_t self, uint32_t *state, uint32_t from, uint32_t end, uint32_t max);
typedef int32_t (*InFn)(uint32_t self, uint32_t *state, uint32_t from, uint32_t from_end, uint32_t *from_next,
                        uint32_t to, uint32_t to_end, uint32_t *to_next);

extern "C" {
uint32_t func_80088140(void);                                  // __get_eh_context
int func_800D59B8(uint32_t self, int unshift);                 // flush before seeking
int32_t func_800D4670(uint32_t file, int32_t off, int dir);    // basic_file seekoff
void func_800D4B0C(uint32_t self);                             // leave read mode
uint32_t func_800C6F80(uint32_t n);                            // operator new[]
void func_800C6FF0(uint32_t p);                                // operator delete[]

static inline void reset_state(uint32_t self) {
    if (B(self + 0xE7))
        func_800D4B0C(self);
    uint32_t g = W(self);
    B(self + 0xE7) = 0;
    B(self + 0xE8) = 0;
    B(self + 0xEA) = 0;
    B(self + 0xE9) = 0;
    W(g + 4) = 0;
    W(g + 0x10) = 0;
    W(g) = 0;
    W(g + 0x14) = 0;
    uint32_t p = W(self + 4);
    W(p + 8) = 0;
    W(p + 0x10) = 0;
    W(p) = 0;
    W(p + 0x14) = 0;
}

static inline int32_t count_ext(uint32_t file, uint32_t from, uint32_t to) {   // bytes, plus one per '\n' in text mode
    if (W(file + 8) & 4)
        return (int32_t)(to - from);
    int32_t nl = 0;
    for (uint32_t q = from; q != to; q++)
        if ((int8_t)B(q) == '\n')
            nl++;
    return nl + (int32_t)(to - from);
}

static inline uint32_t seek_and_reset(uint32_t ret, uint32_t self, uint32_t file, int32_t off, int dir) {
    int32_t pos = func_800D4670(file, off, dir);
    if (pos != -1)
        reset_state(self);
    W(ret) = (uint32_t)pos;
    W(ret + 4) = 0;
    return ret;
}

static inline uint32_t fail(uint32_t ret) {
    W(ret) = 0xFFFFFFFFu;
    W(ret + 4) = 0;
    return ret;
}

uint32_t func_800D5AC8(uint32_t ret, uint32_t self, int32_t off, int dir) {   // seekoff
    func_80088140();
    if (!B(self + 0xE0))
        return fail(ret);
    if (off != 0 && !B(self + 0xE4))
        return fail(ret);
    if (!func_800D59B8(self, off != 0 || dir != 2))
        return fail(ret);
    uint32_t file = self + 0xD4;
    if (dir == 1 || dir == 4)
        return seek_and_reset(ret, self, file, (int32_t)(W(self + 0x124) * off), dir);
    if (dir != 2)
        return fail(ret);
    if (!B(self + 0xE7))
        return seek_and_reset(ret, self, file, (int32_t)(W(self + 0x124) * off), 2);
    uint32_t m = W(self + 0x10C);
    if (m) {
        int32_t ahead = (int32_t)(W(self + 0x110) - (W(W(self)) - m));
        if (off == 0) {
            W(ret + 4) = 0;
            W(ret) = (uint32_t)(func_800D4670(file, 0, 2) - ahead);
            return ret;
        }
        return seek_and_reset(ret, self, file, off - ahead, 2);
    }
    if (B(self + 0xE4)) {
        uint32_t g = W(self);
        int32_t used = (int32_t)(W(self + 0x124) * (W(g) - W(g + 0x10)));
        uint32_t end = W(self + 0x100);
        uint32_t ib = W(self + 0xF4);
        if (used > (int32_t)(end - ib)) {
            W(ret + 4) = 0;
            W(ret) = 0xFFFFFFFFu;
            return ret;
        }
        int32_t ahead = count_ext(file, ib + used, end);
        if (off == 0) {
            W(ret + 4) = 0;
            W(ret) = (uint32_t)(func_800D4670(file, 0, 2) - ahead);
            return ret;
        }
        return seek_and_reset(ret, self, file, off - ahead, 2);
    }
    // variable-width encoding: re-convert what was consumed
    uint32_t g = W(self);
    uint32_t state = W(self + 0x104);
    int32_t consumed = (int32_t)(W(g) - W(g + 0x10));
    uint32_t cvt = W(self + 0x120);
    uint32_t vt = W(cvt + 0xC);
    int32_t extn = ((LenFn)W(vt + 0x3C))(cvt + SH(vt + 0x38), &state, W(self + 0xF4), W(self + 0x100),
                                          (uint32_t)consumed);
    uint32_t state2 = W(self + 0x104);
    uint32_t buf = func_800C6F80((uint32_t)consumed);
    uint32_t bend = buf + consumed;
    uint32_t from_next, to_next = buf;
    cvt = W(self + 0x120);
    vt = W(cvt + 0xC);
    int32_t r = ((InFn)W(vt + 0x1C))(cvt + SH(vt + 0x18), &state2, W(self + 0xF4), W(self + 0xF4) + extn,
                                      &from_next, buf, bend, &to_next);
    int ok = 0;
    if (r != 2) {
        if (r == 3) {
            ok = 1;
        } else if (to_next == bend) {
            ok = 1;
            uint32_t gg = W(self);
            uint32_t q = buf;
            for (uint32_t p = W(gg); p != W(gg + 0x10); p++, q++) {
                if (B(p) != B(q)) {
                    ok = 0;
                    break;
                }
            }
        }
    }
    if (ok) {
        int32_t pos = func_800D4670(file, 0, 2);
        uint32_t ib = W(self + 0xF4);
        int32_t extbytes = count_ext(file, ib, ib + extn);
        int32_t inbuf = count_ext(file, W(self + 0xF4), W(self + 0x100));
        int32_t delta = extbytes - inbuf;
        int32_t np = pos + delta;
        if (pos == -1 || np < 0) {
            ok = 0;
        } else {
            uint32_t st = state;
            if (np != -1) {
                if (B(self + 0xE7))
                    func_800D4B0C(self);
                uint32_t gr = W(self);
                B(self + 0xE9) = 0;
                B(self + 0xE7) = 0;
                B(self + 0xE8) = 0;
                B(self + 0xEA) = 0;
                W(gr + 4) = 0;
                W(gr + 0x10) = 0;
                W(gr) = 0;
                W(gr + 0x14) = 0;
                uint32_t p = W(self + 4);
                W(p + 8) = 0;
                W(p + 0x10) = 0;
                W(p) = 0;
                W(p + 0x14) = 0;
            }
            W(ret) = (uint32_t)np;
            W(ret + 4) = st;
        }
    }
    if (!ok) {
        W(ret) = 0xFFFFFFFFu;
        W(ret + 4) = 0;
    }
    if (buf)
        func_800C6FF0(buf);
    return ret;
}

uint32_t func_800D60D0(uint32_t ret, uint32_t self, uint32_t pos) {   // seekpos
    uint32_t file = self + 0xD4;
    if (!B(file + 0xC))
        return fail(ret);
    if (!func_800D59B8(self, 1))
        return fail(ret);
    int32_t off = (int32_t)W(pos);
    if (off == -1 || func_800D4670(file, off, 1) == -1)
        return fail(ret);
    W(self + 0x104) = W(pos + 4);
    uint32_t st = W(pos + 4);
    reset_state(self);
    W(ret) = (uint32_t)off;
    W(ret + 4) = st;
    return ret;
}
}
