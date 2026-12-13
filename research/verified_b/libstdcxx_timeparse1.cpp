// libstdc++ (GCC 2.95) time_get helpers. 0x800E632C parses input against a strftime-style format on local copies of
// the istreambuf_iterators {streambuf* +0, char +4, eof +5, valid +6} (so the caller's iterators stay put): %a / %A /
// %b / %B / %p match the timepunct name lists (string records of 0x10 bytes: day short +0, day long +0x70, month short
// +0xE0, month long +0x1A0, am/pm +0x260) through 0x800E5ECC and store tm_wday / tm_mon (or add 12 hours for pm);
// %d %H %I %j %m %M %S %y %Y read numbers through 0x800E624C into the tm fields (day 1..31 and month 0..11 checked, failbit
// into *err; the year rebased by 1900); unknown conversions are skipped; other characters must equal the next input
// character (post-increment 0x800DC660). Returns the format position where it stopped. 0x800E6BB4 / 0x800E6C30 read a weekday (both name lists, mod 7) / month (both
// lists, mod 12) into tm and return whether one matched.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);

extern "C" {
uint32_t func_800E5ECC(uint32_t beg, uint32_t end, uint32_t names, uint32_t names_end);
int func_800E624C(uint32_t beg, uint32_t end, uint32_t out);
void func_800DC660(uint32_t ret, uint32_t it, int dummy);   // istreambuf_iterator::operator++(int)
uint32_t func_800E6B90(uint32_t beg, uint32_t end, uint32_t names, uint32_t names_end);

static inline void load(uint32_t it, uint32_t sb) {
    uint32_t g = W(sb);
    int32_t c;
    if ((int32_t)W(g + 4) > 0) {
        c = B(W(g));
    } else {
        uint32_t vt = W(sb + 0xD0);
        c = ((VFn0)W(vt + 0x44))(sb + SH(vt + 0x40));
    }
    B(it + 4) = (uint8_t)c;
    B(it + 6) = 1;
    B(it + 5) = c == -1;
}

static inline void peek(uint32_t it) {
    uint32_t sb = W(it);
    if (sb != 0 && B(it + 6) == 0)
        load(it, sb);
}

uint32_t func_800E632C(uint32_t begp, uint32_t endp, uint32_t fmt, uint32_t fmt_end, uint32_t names, uint32_t err, uint32_t tm) {
    volatile uint32_t b[2], e[2], tmp[2];
    b[0] = W(begp);
    b[1] = W(begp + 4);
    e[0] = W(endp);
    e[1] = W(endp + 4);
    uint32_t bi = (uint32_t)b, ei = (uint32_t)e;
    for (;; fmt++) {
        peek(bi);
        peek(ei);
        if (B(bi + 5) == B(ei + 5))
            break;
        if (fmt == fmt_end)
            break;
        if (B(fmt) == '%') {
            int32_t c = (int8_t)B(++fmt);
            uint32_t r, lim;
            int ok;
            switch (c) {
            case 'a':
                lim = names + 0x70;
                r = func_800E5ECC(bi, ei, names, lim);
                if (r == lim)
                    return fmt;
                W(tm + 0x18) = (uint32_t)((int32_t)(r - names) >> 4);
                break;
            case 'A':
                lim = names + 0xE0;
                r = func_800E5ECC(bi, ei, names + 0x70, lim);
                if (r == lim)
                    return fmt;
                W(tm + 0x18) = (uint32_t)(((int32_t)(r - names) >> 4) - 7);
                break;
            case 'b':
                lim = names + 0x1A0;
                r = func_800E5ECC(bi, ei, names + 0xE0, lim);
                if (r == lim)
                    return fmt;
                W(tm + 0x10) = (uint32_t)((int32_t)(r - 0xE0 - names) >> 4);
                break;
            case 'B':
                lim = names + 0x260;
                r = func_800E5ECC(bi, ei, names + 0x1A0, lim);
                if (r == lim)
                    return fmt;
                W(tm + 0x10) = (uint32_t)(((int32_t)(r - 0xE0 - names) >> 4) - 12);
                break;
            case 'd':
                ok = func_800E624C(bi, ei, tm + 0xC);
                if (!ok || (int32_t)W(tm + 0xC) <= 0 || (int32_t)W(tm + 0xC) > 31) {
                    W(err) = W(err) | 4;
                    return fmt;
                }
                break;
            case 'H':
            case 'I':
                if (!func_800E624C(bi, ei, tm + 8))
                    return fmt;
                break;
            case 'j':
                if (!func_800E624C(bi, ei, tm + 0x1C))
                    return fmt;
                break;
            case 'm': {
                ok = func_800E624C(bi, ei, tm + 0x10);
                int32_t m = (int32_t)W(tm + 0x10) - 1;
                W(tm + 0x10) = (uint32_t)m;
                if (!ok || m < 0 || m > 11) {
                    W(err) = W(err) | 4;
                    return fmt;
                }
                break;
            }
            case 'M':
                if (!func_800E624C(bi, ei, tm + 4))
                    return fmt;
                break;
            case 'p':
                lim = names + 0x280;
                r = func_800E5ECC(bi, ei, names + 0x260, lim);
                if (r == lim)
                    return fmt;
                if (r == names + 0x270)
                    W(tm + 8) = W(tm + 8) + 12;
                break;
            case 'S':
                if (!func_800E624C(bi, ei, tm))
                    return fmt;
                break;
            case 'y':
                if (!func_800E624C(bi, ei, tm + 0x14))
                    return fmt;
                break;
            case 'Y':
                ok = func_800E624C(bi, ei, tm + 0x14);
                W(tm + 0x14) = W(tm + 0x14) - 1900;
                if (!ok)
                    return fmt;
                break;
            default:
                break;
            }
        } else {
            uint32_t ti = (uint32_t)tmp;
            func_800DC660(ti, bi, 0);
            if (B(ti + 6) == 0)
                load(ti, W(ti));
            if (B(ti + 4) != B(fmt))
                return fmt;
        }
    }
    return fmt;
}

int func_800E6BB4(uint32_t beg, uint32_t end, uint32_t names, uint32_t tm) {
    uint32_t lim = names + 0xE0;
    uint32_t r = func_800E6B90(beg, end, names, lim);
    int32_t k = (int32_t)(r - names) >> 4;
    W(tm + 0x18) = (uint32_t)(k % 7);
    return r != lim;
}

int func_800E6C30(uint32_t beg, uint32_t end, uint32_t names, uint32_t tm) {
    uint32_t lim = names + 0x260;
    uint32_t r = func_800E5ECC(beg, end, names + 0xE0, lim);
    int32_t k = (int32_t)(r - 0xE0 - names) >> 4;
    W(tm + 0x10) = (uint32_t)(k % 12);
    return r != lim;
}
}
