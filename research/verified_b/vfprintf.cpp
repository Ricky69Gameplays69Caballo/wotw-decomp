// Library vfprintf core (0x800835FC, func_800835FC; called by sprintf / printf). A cut-down BSD vfprintf: the format is
// scanned with _mbtowc_r, conversions c d i D o O u U x X p s n e E f g G (floats through the local ftoa 0x80082F68),
// flags # - + space 0, width / precision (also *), length h l ll q L. Output goes to a string stream (flag 0x200:
// copied at fp->_p) or to the file descriptor fp->_file through the write routine 0x80083450, flushed at the end.
// va_arg is expanded exactly as GCC did it for the PowerPC SVR4 va_list (signed register counters, unaligned overflow).
#include <stdint.h>
extern "C" {

void func_80085E14(void *reent);                                        // per-call library init
int func_8008674C(void *r, int32_t *pwc, const char *s, uint32_t n, int32_t *state);   // _mbtowc_r
void *func_800827D0(void *dst, const void *src, uint32_t n);            // memcpy
void func_80083450(int fd, const void *buf, uint32_t n, int flush);     // write to the descriptor
double func_80086604(double x);                                         // log10
char *func_80082F68(int prec, int fmt, int trim, char *signp, double v);   // ftoa
void *func_80086A68(const void *s, int c, uint32_t n);                  // memchr
uint32_t func_80082B58(const char *s);                                  // strlen
uint64_t func_80087C6C(uint64_t a, uint64_t b);                         // __umoddi3
uint64_t func_80087788(uint64_t a, uint64_t b);                         // __udivdi3

#define B(p, o) (*(uint8_t *)((uint8_t *)(p) + (o)))
#define H(p, o) (*(uint16_t *)((uint8_t *)(p) + (o)))
#define W(p, o) (*(uint32_t *)((uint8_t *)(p) + (o)))
#define SDAW(off) (*(uint32_t *)(0x802613A0u - (off)))
#define D(a) (*(const double *)(0x800F0000u + (a)))
#define BLANKS ((const char *)0x800F6DE8u)
#define ZEROES ((const char *)0x800F6DF8u)

enum { ALT = 1, HEXPREFIX = 2, LADJUST = 4, LONGDBL = 8, LONGINT = 0x10, QUADINT = 0x20, SHORTINT = 0x40, ZEROPAD = 0x80 };

// va_list: +0 gpr (signed byte), +1 fpr, +4 overflow area, +8 register save area (GPRs, then FPRs at +0x20)
static inline uint8_t *va_word(uint8_t *ap) {
    int32_t g = (int8_t)B(ap, 0);
    uint8_t *p;
    if ((uint32_t)(g + 1) <= 8) {
        p = (uint8_t *)W(ap, 8) + g * 4;
        B(ap, 0) = B(ap, 0) + 1;
    } else {
        if (g <= 7) B(ap, 0) = 8;
        p = (uint8_t *)W(ap, 4);
        W(ap, 4) = (uint32_t)(p + 4);
    }
    return p;
}

static inline uint8_t *va_dword(uint8_t *ap) {
    int32_t g = (int8_t)B(ap, 0);
    uint8_t *p;
    if ((uint32_t)(g + 2) <= 8) {
        if (B(ap, 0) & 1) B(ap, 0) = B(ap, 0) + 1;
        p = (uint8_t *)W(ap, 8) + (int8_t)B(ap, 0) * 4;
        B(ap, 0) = B(ap, 0) + 2;
    } else {
        if (g <= 7) B(ap, 0) = 8;
        p = (uint8_t *)W(ap, 4);
        W(ap, 4) = (uint32_t)(p + 8);
    }
    return p;
}

static inline uint8_t *va_double(uint8_t *ap) {
    int32_t f = (int8_t)B(ap, 1);
    uint8_t *p;
    if (f <= 7) {
        p = (uint8_t *)W(ap, 8) + 0x20 + f * 8;
        B(ap, 1) = B(ap, 1) + 1;
    } else {
        p = (uint8_t *)W(ap, 4);
        W(ap, 4) = (uint32_t)(p + 8);
    }
    return p;
}

static inline void to_fd(uint8_t *fp, const void *s, uint32_t n) {
    if (W(fp, 0xC) == 0) H(fp, 0xE) = 1;
    func_80083450((int16_t)H(fp, 0xE), s, n, 0);
}

static inline void print(uint8_t *fp, const void *s, uint32_t n) {
    if (H(fp, 0xC) & 0x200) {
        func_800827D0((void *)W(fp, 0), s, n);
        W(fp, 0) = W(fp, 0) + n;
    } else {
        to_fd(fp, s, n);
    }
}

static inline void pad(uint8_t *fp, int32_t n, const char *with) {
    if (n <= 0) return;
    while (n > 16) {
        if (H(fp, 0xC) & 0x200) {
            uint8_t *d = (uint8_t *)W(fp, 0);
            W(d, 0) = W(with, 0);
            W(d, 0xC) = W(with, 0xC);
            W(d, 4) = W(with, 4);
            W(d, 8) = W(with, 8);
            W(fp, 0) = W(fp, 0) + 0x10;
        } else {
            to_fd(fp, with, 0x10);
        }
        n -= 0x10;
    }
    print(fp, with, n);
}

static inline uint64_t sarg(uint8_t *ap, uint32_t flags) {
    if (flags & QUADINT) {
        uint8_t *p = va_dword(ap);
        return ((uint64_t)W(p, 0) << 32) | W(p, 4);
    }
    if (flags & LONGINT) return (uint64_t)(int64_t)(int32_t)W(va_word(ap), 0);
    if (flags & SHORTINT) return (uint64_t)(int64_t)(int16_t)H(va_word(ap), 2);
    return (uint64_t)(int64_t)(int32_t)W(va_word(ap), 0);
}

static inline uint64_t uarg(uint8_t *ap, uint32_t flags) {
    if (flags & QUADINT) {
        uint8_t *p = va_dword(ap);
        return ((uint64_t)W(p, 0) << 32) | W(p, 4);
    }
    if (flags & LONGINT) return W(va_word(ap), 0);
    if (flags & SHORTINT) return H(va_word(ap), 2);
    return W(va_word(ap), 0);
}

int func_800835FC(void *reent, uint8_t *fp, const char *fmt, uint8_t *ap) {
    int32_t ret = 0, wc, state, n, width, prec, dprec, realsz, size, fieldsz;
    uint32_t flags, base;
    uint64_t uq;
    char buf[0x15C], sign, ox[2], *cp;
    const char *fmt0, *xdigs = 0;
    int ch;

    func_80085E14(reent);
    state = 0;
    for (;;) {
        fmt0 = fmt;
        for (;;) {
            n = func_8008674C((void *)SDAW(0x7ED4), &wc, fmt, SDAW(0x7EE8), &state);
            if (n <= 0) break;
            fmt += n;
            if (wc == '%') {
                fmt--;
                break;
            }
        }
        if (fmt - fmt0 != 0) {
            print(fp, fmt0, fmt - fmt0);
            ret += fmt - fmt0;
        }
        if (n <= 0) break;
        fmt++;
        flags = 0;
        dprec = 0;
        width = 0;
        prec = -1;
        sign = 0;
    rflag:
        ch = (int8_t)*fmt++;
    reswitch:
        switch (ch) {
        case ' ':
            if (!sign) sign = ' ';
            goto rflag;
        case '#':
            flags |= ALT;
            goto rflag;
        case '*':
            width = W(va_word(ap), 0);
            if (width >= 0) goto rflag;
            width = -width;
            /* fall through */
        case '-':
            flags |= LADJUST;
            goto rflag;
        case '+':
            sign = '+';
            goto rflag;
        case '.':
            ch = (int8_t)*fmt++;
            if (ch == '*') {
                n = W(va_word(ap), 0);
                prec = n < -1 ? -1 : n;
                goto rflag;
            }
            n = 0;
            while ((uint32_t)(ch - '0') <= 9) {
                n = 10 * n + ch - '0';
                ch = (int8_t)*fmt++;
            }
            prec = n < -1 ? -1 : n;
            goto reswitch;
        case '0':
            flags |= ZEROPAD;
            goto rflag;
        case '1': case '2': case '3': case '4': case '5': case '6': case '7': case '8': case '9':
            n = 0;
            do {
                n = 10 * n + ch - '0';
                ch = (int8_t)*fmt++;
            } while ((uint32_t)(ch - '0') <= 9);
            width = n;
            goto reswitch;
        case 'L':
            flags |= LONGDBL;
            goto rflag;
        case 'h':
            flags |= SHORTINT;
            goto rflag;
        case 'l':
            if (*fmt == 'l') {
                fmt++;
                flags |= QUADINT;
            } else {
                flags |= LONGINT;
            }
            goto rflag;
        case 'q':
            flags |= QUADINT;
            goto rflag;
        case 'c':
            cp = buf;
            *cp = (char)B(va_word(ap), 3);
            size = 1;
            sign = 0;
            break;
        case 'D':
            flags |= LONGINT;
            /* fall through */
        case 'd':
        case 'i':
            uq = sarg(ap, flags);
            if ((int64_t)uq < 0) {
                uq = -uq;
                sign = '-';
            }
            base = 1;
            goto number;
        case 'e': case 'E': case 'f': case 'g': case 'G': {
            int trim = 0;
            double d;
            if (prec == -1) prec = 6;
            d = *(const double *)va_double(ap);
            if (ch == 'g' || ch == 'G') {
                double mag;
                if (d == D(0x6E58)) mag = D(0x6E60);
                else mag = func_80086604(d >= D(0x6E58) ? d : -d);
                if (mag < D(0x6E68) || mag >= (double)prec) ch = ch == 'g' ? 'e' : 'E';
                else ch = 'f';
                trim = 1;
            }
            if (flags & ALT) {
                if (prec == 0) prec = 1;
                trim = 0;
            }
            cp = func_80082F68(prec, (int8_t)ch, trim, &sign, d);
            size = func_80082B58(cp);
            break;
        }
        case 'n':
            if (flags & QUADINT) {
                uint8_t *p = (uint8_t *)W(va_word(ap), 0);
                W(p, 0) = ret >> 31;
                W(p, 4) = ret;
            } else if (flags & LONGINT) {
                *(int32_t *)W(va_word(ap), 0) = ret;
            } else if (flags & SHORTINT) {
                *(int16_t *)W(va_word(ap), 0) = ret;
            } else {
                *(int32_t *)W(va_word(ap), 0) = ret;
            }
            continue;
        case 'O':
            flags |= LONGINT;
            /* fall through */
        case 'o':
            uq = uarg(ap, flags);
            base = 0;
            goto nosign;
        case 'p':
            uq = W(va_word(ap), 0);
            base = 2;
            xdigs = (const char *)0x800F6E08u;
            flags |= HEXPREFIX;
            ch = 'x';
            goto nosign;
        case 's':
            cp = (char *)W(va_word(ap), 0);
            if (cp == 0) cp = (char *)0x800F6E1Cu;
            if (prec >= 0) {
                char *p = (char *)func_80086A68(cp, 0, prec);
                if (p != 0) {
                    size = p - cp;
                    if (size > prec) size = prec;
                } else {
                    size = prec;
                }
            } else {
                size = func_80082B58(cp);
            }
            sign = 0;
            break;
        case 'U':
            flags |= LONGINT;
            /* fall through */
        case 'u':
            uq = uarg(ap, flags);
            base = 1;
            goto nosign;
        case 'X':
            xdigs = (const char *)0x800F6E24u;
            goto hex;
        case 'x':
            xdigs = (const char *)0x800F6E08u;
        hex:
            uq = uarg(ap, flags);
            base = 2;
            if ((flags & ALT) && uq != 0) flags |= HEXPREFIX;
        nosign:
            sign = 0;
        number:
            if ((dprec = prec) >= 0) flags &= ~ZEROPAD;
            cp = buf + 0x15C;
            if (uq != 0 || prec != 0) {
                switch (base) {
                case 0:
                    do {
                        *--cp = (uq & 7) + '0';
                        uq >>= 3;
                    } while (uq);
                    if ((flags & ALT) && *cp != '0') *--cp = '0';
                    break;
                case 1:
                    while (uq > 9) {
                        *--cp = (char)func_80087C6C(uq, 10) + '0';
                        uq = func_80087788(uq, 10);
                    }
                    *--cp = (char)uq + '0';
                    break;
                case 2:
                    do {
                        *--cp = xdigs[uq & 15];
                        uq >>= 4;
                    } while (uq);
                    break;
                default:
                    cp = (char *)0x800F6E38u;
                    size = func_80082B58(cp);
                    goto skipsize;
                }
            }
            size = buf + 0x15C - cp;
        skipsize:
            break;
        default:
            if (ch == 0) goto done;
            cp = buf;
            *cp = ch;
            size = 1;
            sign = 0;
            break;
        }

        fieldsz = size;
        if (fieldsz < dprec) fieldsz = dprec;
        realsz = fieldsz;
        if (sign) realsz++;
        else if (flags & HEXPREFIX) realsz += 2;
        if ((flags & (LADJUST | ZEROPAD)) == 0) pad(fp, width - realsz, BLANKS);
        if (sign) {
            if (H(fp, 0xC) & 0x200) {
                *(char *)W(fp, 0) = sign;
                W(fp, 0) = W(fp, 0) + 1;
            } else {
                to_fd(fp, &sign, 1);
            }
        } else if (flags & HEXPREFIX) {
            ox[0] = '0';
            ox[1] = ch;
            if (H(fp, 0xC) & 0x200) {
                *(uint16_t *)W(fp, 0) = 0x3000 | (uint8_t)ch;
                W(fp, 0) = W(fp, 0) + 2;
            } else {
                to_fd(fp, ox, 2);
            }
        }
        if ((flags & (LADJUST | ZEROPAD)) == ZEROPAD) pad(fp, width - realsz, ZEROES);
        pad(fp, dprec - size, ZEROES);
        print(fp, cp, size);
        if (flags & LADJUST) pad(fp, width - realsz, BLANKS);
        ret += width > realsz ? width : realsz;
    }
done:
    if (!(H(fp, 0xC) & 0x200)) func_80083450((int16_t)H(fp, 0xE), 0, 0, 1);
    return ret;
}
}
