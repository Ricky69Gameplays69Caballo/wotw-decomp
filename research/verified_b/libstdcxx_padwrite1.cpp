// libstdc++ (GCC 2.95) __pad_and_write helper (0x800E6E8C): write n characters to an ostreambuf_iterator {streambuf*
// +0, ok +4} padded with fill to the field width according to the adjustfield (flags & 7): left (1) writes then pads;
// internal (4) keeps a leading sign (plus / minus) or a "0x"-style two-character prefix (hex with showbase, flags &
// 0x238 == 0x210) before the padding; anything else pads first. Each put goes through the put record (W(sb+4):
// pointer +0, room +8, counter +0x14) or the virtual overflow (thunk vtable +0xD0, slot +0x68) and clears ok when it
// returns EOF; nothing is written once ok is clear. The final iterator is returned through ret. 0x800E7B28 is the
// [begin, end) variant without the two-character prefix case.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn1)(uint32_t self, int32_t c);

extern "C" {

static inline void put(volatile uint32_t *it, uint8_t c) {
    uint32_t ok = 0;
    if (it[1]) {
        uint32_t sb = it[0];
        uint32_t g = W(sb + 4);
        int32_t r;
        int32_t room = (int32_t)W(g + 8);
        if (room > 0) {
            uint32_t p = W(g);
            W(g + 8) = (uint32_t)(room - 1);
            W(g) = p + 1;
            W(g + 0x14) = W(g + 0x14) - 1;
            B(p) = c;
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

static inline void copy(volatile uint32_t *it, uint32_t s, int32_t n) {
    for (; n > 0; n--)
        put(it, B(s++));
}

static inline void pad(volatile uint32_t *it, uint8_t fill, int32_t n) {
    for (; n > 0; n--)
        put(it, fill);
}

uint32_t func_800E6E8C(uint32_t ret, uint32_t s, int32_t n, uint32_t sp, uint32_t flags, int32_t width, int32_t fill, int32_t plus,
                       int32_t minus) {
    volatile uint32_t it[2];
    it[0] = W(sp);
    it[1] = W(sp + 4);
    uint8_t f = (uint8_t)fill;
    int8_t mi = (int8_t)minus;
    if (n >= width) {
        copy(it, s, n);
    } else {
        int32_t padn = width - n;
        uint32_t adj = flags & 7;
        if (adj == 1) {
            copy(it, s, n);
            pad(it, f, padn);
        } else if (adj == 4 && n != 0 && ((int8_t)B(s) == plus || (int8_t)B(s) == mi)) {
            put(it, B(s));
            pad(it, f, padn);
            copy(it, s + 1, n - 1);
        } else if (adj == 4 && n > 1 && (flags & 0x238) == 0x210) {
            put(it, B(s));
            put(it, B(s + 1));
            pad(it, f, padn);
            copy(it, s + 2, n - 2);
        } else {
            pad(it, f, padn);
            copy(it, s, n);
        }
    }
    W(ret) = it[0];
    W(ret + 4) = it[1];
    return ret;
}

uint32_t func_800E7B28(uint32_t ret, uint32_t s, uint32_t e, uint32_t sp, uint32_t flags, int32_t width, int32_t fill, int32_t plus,
                       int32_t minus) {
    volatile uint32_t it[2];
    it[0] = W(sp);
    it[1] = W(sp + 4);
    uint8_t f = (uint8_t)fill;
    int8_t mi = (int8_t)minus;
    int32_t n = (int32_t)(e - s);
    if (width <= n) {
        copy(it, s, n);
    } else {
        int32_t padn = width - n;
        uint32_t adj = flags & 7;
        if (adj == 1) {
            copy(it, s, n);
            pad(it, f, padn);
        } else if (adj == 4 && s != e && ((int8_t)B(s) == plus || (int8_t)B(s) == mi)) {
            put(it, B(s));
            pad(it, f, padn);
            copy(it, s + 1, (int32_t)(e - (s + 1)));
        } else {
            pad(it, f, padn);
            copy(it, s, n);
        }
    }
    W(ret) = it[0];
    W(ret + 4) = it[1];
    return ret;
}
}
