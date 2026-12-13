// newlib stdlib/mbtowc_r.c: _mbtowc_r (0x8008674C, func_8008674C). Converts one multibyte character for the reent's
// locale (+0x34): "C-SJIS" and "C-EUCJP" two-byte codes, "C-JIS" through the escape-sequence state machine (action table
// 0x801841E4, next-state table 0x80184034, 9 character classes per state), otherwise single bytes.
#include <stdint.h>
extern "C" {

uint32_t func_80082B58(const char *s);                 // strlen
int func_80082A2C(const char *a, const char *b);       // strcmp

#define JIS_ACTION ((const uint32_t *)0x801841E4u)
#define JIS_STATE ((const uint32_t *)0x80184034u)

enum { COPY_A, COPY_J, COPY_J2, MAKE_A, MAKE_J, NOOP, EMPTY, ERROR };
enum { ESCAPE, DOLLAR, BRACKET, AT, B, J, NUL, JIS_CHAR, OTHER };

int func_8008674C(uint8_t *r, int32_t *pwc, const char *s, uint32_t n, int32_t *state) {
    int32_t dummy;
    const uint8_t *t = (const uint8_t *)s;
    const char *loc = *(const char **)(r + 0x34);

    if (pwc == 0) pwc = &dummy;
    if (s != 0 && n == 0) return -1;
    if (loc == 0 || func_80082B58(loc) <= 1) {
    } else if (!func_80082A2C(loc, (const char *)0x800F701Cu)) {     // "C-SJIS"
        if (s == 0) return 0;
        if ((uint32_t)(t[0] - 0x81) <= 0x1E || (uint32_t)(t[0] - 0xE0) <= 0xF) {
            if (n <= 1) return -1;
            if ((uint32_t)(t[1] - 0x40) <= 0x3E || (uint32_t)(t[1] - 0x80) <= 0x7C) {
                *pwc = (t[0] << 8) + t[1];
                return 2;
            }
            return -1;
        }
    } else if (!func_80082A2C(loc, (const char *)0x800F7024u)) {     // "C-EUCJP"
        if (s == 0) return 0;
        if ((uint32_t)(t[0] - 0xA1) <= 0x5D) {
            if (n <= 1) return -1;
            if ((uint32_t)(t[1] - 0xA1) <= 0x5D) {
                *pwc = (t[0] << 8) + t[1];
                return 2;
            }
            return -1;
        }
    } else if (!func_80082A2C(loc, (const char *)0x800F702Cu)) {     // "C-JIS"
        uint32_t cur, i;
        const uint8_t *ptr;
        if (s == 0) {
            *state = 0;
            return 1;
        }
        cur = *state ? 3 : 0;
        ptr = t;
        for (i = 0; i < n; i++) {
            uint32_t ch, action;
            switch (t[i]) {
            case 0x1B: ch = ESCAPE; break;
            case '$': ch = DOLLAR; break;
            case '@': ch = AT; break;
            case '(': ch = BRACKET; break;
            case 'B': ch = B; break;
            case 'J': ch = J; break;
            case 0: ch = NUL; break;
            default: ch = (uint32_t)(t[i] - 0x21) <= 0x5D ? JIS_CHAR : OTHER; break;
            }
            action = JIS_ACTION[cur * 9 + ch];
            cur = JIS_STATE[cur * 9 + ch];
            switch (action) {
            case NOOP:
                break;
            case EMPTY:
                *state = 0;
                *pwc = 0;
                return i;
            case COPY_A:
                *state = 0;
                *pwc = *ptr;
                return i + 1;
            case COPY_J:
                *state = 0;
                *pwc = (ptr[0] << 8) + ptr[1];
                return i + 1;
            case COPY_J2:
                *state = 1;
                *pwc = (ptr[0] << 8) + ptr[1];
                return (ptr - t) + 2;
            case MAKE_A:
            case MAKE_J:
                ptr = t + i + 1;
                break;
            default:
                return -1;
            }
        }
        return -1;
    }
    if (s == 0) return 0;
    *pwc = *t;
    if (*t == 0) return 0;
    return 1;
}
}
