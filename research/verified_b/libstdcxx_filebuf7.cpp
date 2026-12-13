// GNU libstdc++ basic_filebuf<char> (layout as in libstdcxx_filebuf6.cpp): 0x800D52A8 overflow (codecvt::out over the
// put area, writing converted chunks; the conversion state is copied for each attempt) and 0x800D5550 close (flush
// through the virtual overflow(eof) at vtable +0x68, unshift, close the file, clear every buffer pointer).
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*OutFn)(uint32_t self, uint32_t *state, uint32_t from, uint32_t from_end, uint32_t *from_next,
                         uint32_t to, uint32_t to_end, uint32_t *to_next);
typedef int32_t (*OvfFn)(uint32_t self, int32_t c);

extern "C" {
int func_800D5198(uint32_t self);                               // enter write mode
int32_t func_800D5270(uint32_t self);                           // write error
int func_800D45FC(uint32_t file, uint32_t buf, int32_t n);      // basic_file write-all
int func_800D547C(uint32_t self);                               // unshift
void func_800D4B0C(uint32_t self);                              // leave read mode
int func_800D4560(uint32_t file);                               // basic_file close

int32_t func_800D52A8(uint32_t self, int32_t c) {   // overflow
    if (!B(self + 0xE8) && !func_800D5198(self))
        return -1;
    uint32_t from = W(self + 0xEC);
    uint32_t n = W(self + 0xF0) - 1 - from;
    uint32_t p = W(self + 4);
    uint32_t end = W(p);
    W(p + 8) = n;
    W(p + 0x10) = from;
    W(p) = from;
    W(p + 0x14) = n;
    if (c != -1) {
        B(end) = (uint8_t)c;
        end++;
    }
    while (from != end) {
        uint32_t state = W(self + 0x104);
        uint32_t cvt = W(self + 0x120);
        uint32_t vt = W(cvt + 0xC);
        uint32_t from_next = from;
        uint32_t to_next = W(self + 0xF4);
        int32_t r = ((OutFn)W(vt + 0x14))(cvt + SH(vt + 0x10), &state, from, end, &from_next, W(self + 0xF4),
                                          W(self + 0xF8), &to_next);
        if (r == 3) {
            if (func_800D45FC(self + 0xD4, from, (int32_t)(end - from)))
                return c == -1 ? 0 : c;
            return func_800D5270(self);
        }
        if (r == 2)
            return func_800D5270(self);
        uint32_t fn = from_next;
        if (!(fn == end && (int32_t)(to_next - W(self + 0xF4)) == (int32_t)(W(self + 0x124) * (end - from)))) {
            if (B(self + 0xE4) || fn == from)
                return func_800D5270(self);
        }
        if (!func_800D45FC(self + 0xD4, W(self + 0xF4), (int32_t)(to_next - W(self + 0xF4))))
            return func_800D5270(self);
        from = from_next;
    }
    return c == -1 ? 0 : c;
}

uint32_t func_800D5550(uint32_t self) {   // close
    int ok = B(self + 0xE0) ? 1 : 0;
    if (B(self + 0xE8)) {
        int r = 0;
        if (ok) {
            uint32_t vt = W(self + 0xD0);
            r = ((OvfFn)W(vt + 0x6C))(self + SH(vt + 0x68), -1) != -1;
        }
        ok = r;
        func_800D547C(self);
    } else if (B(self + 0xE7)) {
        func_800D4B0C(self);
    }
    int closed = 0;
    if (func_800D4560(self + 0xD4) && ok)
        closed = 1;
    uint32_t g = W(self);
    W(self + 0x108) = 0;
    W(self + 0x104) = 0;
    W(self + 0x100) = 0;
    W(self + 0xFC) = 0;
    W(self + 0x10C) = 0;
    W(self + 0x110) = 0;
    W(g + 4) = 0;
    W(g + 0x10) = 0;
    W(g) = 0;
    W(g + 0x14) = 0;
    uint32_t p = W(self + 4);
    W(p + 8) = 0;
    W(p + 0x10) = 0;
    W(p) = 0;
    W(p + 0x14) = 0;
    B(self + 0xE7) = 0;
    W(self + 0x11C) = 0;
    W(self + 0x118) = 0;
    W(self + 0x114) = 0;
    B(self + 0xEA) = 0;
    B(self + 0xE9) = 0;
    B(self + 0xE8) = 0;
    return closed ? self : 0;
}
}
