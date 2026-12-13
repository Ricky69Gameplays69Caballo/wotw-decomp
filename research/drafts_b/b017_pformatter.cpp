// UNVERIFIED draft. func_800835FC (0x800835FC..0x80084A40, 5188 B): MSL printf engine ( __pformatter(file, format, va_list) ).
// UNRESOLVED in this draft: the %g/%G choice between %e and %f (asm 0x80083C24..0x80083CD0 compares log10(|v|) from func_80086604 with the
// precision and switches the format letter), exact placement of the 0x2D/'+'/' ' sign versus zero padding, and the %n 64-bit store.
// The original expands every va_arg() inline against the EABI va_list {char gpr; char fpr; ...; overflow; reg_save}; here they are written as helpers.
#include "H_common.h"
extern "C" {

struct VaList { int8_t gpr; int8_t fpr; uint16_t pad; uint8_t *overflow; uint8_t *regs; };   // +0 gpr count, +1 fpr count, +4 overflow area, +8 register save area
struct PFile {                      // r28
    uint8_t *position;              // +0   write pointer (string mode)
    uint32_t pad1, pad2;
    uint16_t mode;                  // +0xC  bit 0x200 : write straight into memory at `position`; otherwise through the file layer
    int16_t  handle;                // +0xE
};

// next word-sized argument (inline expansion of va_arg(ap, int)): from the register save area (index < 8) or the overflow area
static uint32_t va_word(VaList *ap) {
    int idx = ap->gpr;
    if (idx + 1 <= 8 && idx + 1 >= 0 && (static_cast<uint32_t>(idx + 1) <= 8u)) { uint8_t *p = ap->regs + idx * 4; ap->gpr = static_cast<int8_t>(idx + 1); return *reinterpret_cast<uint32_t *>(p); }
    uint8_t *p = ap->overflow; if (idx <= 7) ap->gpr = 8; ap->overflow = p + 4; return *reinterpret_cast<uint32_t *>(p);
}
// next 64-bit integer: even register pair or 8-aligned overflow slot
static uint64_t va_dword(VaList *ap) {
    int idx = ap->gpr;
    if (idx + 2 <= 8) { if (idx & 1) { ++idx; } uint8_t *p = ap->regs + idx * 4; ap->gpr = static_cast<int8_t>(idx + 2); return *reinterpret_cast<uint64_t *>(p); }
    ap->gpr = 8;
    uint8_t *p = reinterpret_cast<uint8_t *>((reinterpret_cast<uintptr_t>(ap->overflow) + 7u) & ~7u);
    ap->overflow = p + 8; return *reinterpret_cast<uint64_t *>(p);
}
static double va_double(VaList *ap) {
    int idx = ap->fpr;
    if (idx < 8) { uint8_t *p = ap->regs + 0x20 + idx * 8; ap->fpr = static_cast<int8_t>(idx + 1); return *reinterpret_cast<double *>(p); }
    uint8_t *p = ap->overflow; ap->overflow = p + 8; return *reinterpret_cast<double *>(p);
}

// helpers reached by absolute address
typedef int32_t (*Mbtowc)(void *locale, uint8_t *out_char_buf, const char *s, void *state0, void *state1);   // 0x8008674C : returns bytes consumed (<=0 at end/error)
static inline void file_write(PFile *f, const void *src, int32_t n, int32_t flush) { reinterpret_cast<void (*)(int32_t, const void *, int32_t, int32_t)>(0x80083450u)(f->handle, src, n, flush); }
static inline void copy(void *d, const void *s, int32_t n) { reinterpret_cast<void (*)(void *, const void *, int32_t)>(0x800827D0u)(d, s, n); }

// emit `n` bytes either into memory (mode 0x200) or through the file layer, remembering that an unset handle defaults to 1
static void put(PFile *f, const void *src, int32_t n) {
    if (f->mode & 0x200) { copy(f->position, src, n); f->position += n; }
    else { if (*reinterpret_cast<uint32_t *>(reinterpret_cast<uint8_t *>(f) + 0xC) == 0) f->handle = 1; file_write(f, src, n, 0); }
}
// emit a run of `n` pad characters using the 16-byte pattern tables at 0x80096DE8 (spaces) / 0x80096DF8 (zeros)
static void pad(PFile *f, uint32_t pattern_table, int32_t n) {
    while (n > 16) { put(f, reinterpret_cast<const void *>(pattern_table), 16); n -= 16; }
    if (n > 0) put(f, reinterpret_cast<const void *>(pattern_table), n);
}

// flags (r24): 1 '#', 2 prefix 0x/0X pending, 4 '-', 0x80 '0', 8 'L', 0x10 'l', 0x20 'll'/'q', 0x40 'h'
int func_800835FC(void *unused_r3, PFile *file, const char *format, VaList *ap) {
    int total = 0;                                                  // r15 : characters produced
    reinterpret_cast<void (*)(void)>(0x80085E14u)();                // locale init
    for (;;) {
        // copy the literal text up to the next '%'
        const char *literal = format;                               // r27
        uint32_t wc;
        for (;;) {
            int32_t used = reinterpret_cast<int32_t (*)(uint32_t, uint32_t *, const char *, uint32_t, uint32_t)>(0x8008674Cu)(
                U32(0x802613A0u - 0x7ED4u), &wc, format, U32(0x802613A0u - 0x7EE8u), 0);
            if (used <= 0) break;
            format += used;
            if (wc == '%') { --format; break; }
        }
        const int32_t literal_len = static_cast<int32_t>(format - literal);
        if (literal_len != 0) { put(file, literal, literal_len); total += literal_len; }
        if (*format == 0 || (format == literal && false)) break;   // end of format (returned from mbtowc with no '%')
        ++format;                                                  // skip '%'

        // ----- parse flags / width / precision / length -----
        char sign = 0; uint32_t flags = 0; int width = 0, precision = -1;
        int ch;
        for (;;) {
            ch = static_cast<int8_t>(*format++);
            if (ch == ' ')      { if (sign == 0) sign = ' '; }
            else if (ch == '+') { sign = '+'; }
            else if (ch == '#') { flags |= 1; }
            else if (ch == '-') { flags |= 4; }
            else if (ch == '0') { flags |= 0x80; }
            else if (ch == '*') { int w = static_cast<int32_t>(va_word(ap)); if (w < 0) { w = -w; flags |= 4; } width = w; }
            else if (ch >= '1' && ch <= '9') { width = 0; do { width = width * 10 + (ch - '0'); ch = static_cast<int8_t>(*format++); } while (ch >= '0' && ch <= '9'); --format; continue_switch: break; }
            else if (ch == '.') {
                ch = static_cast<int8_t>(*format++);
                if (ch == '*') { precision = static_cast<int32_t>(va_word(ap)); if (precision < 0) precision = -1; }
                else { precision = 0; while (ch >= '0' && ch <= '9') { precision = precision * 10 + (ch - '0'); ch = static_cast<int8_t>(*format++); } --format; }
            }
            else if (ch == 'L') { flags |= 8; }
            else if (ch == 'h') { flags |= 0x40; }
            else if (ch == 'l') { if (*format == 'l') { ++format; flags |= 0x20; } else flags |= 0x10; }
            else if (ch == 'q') { flags |= 0x20; }
            else break;
        }
        if (precision >= 0) flags &= ~0x80u;                        // precision cancels zero padding

        // ----- conversion -----
        char scratch[0x160]; const char *body = nullptr; int body_len = 0; char sign_char = sign; uint32_t hex_prefix_char = 0; bool has_prefix = false;
        const char *digit_table = nullptr;
        bool done_arg = false;
        char tmp[0x160 - 4];
        char *end = tmp + sizeof(tmp);
        char *p = end;
        switch (ch) {
        case 'c': { const char c = static_cast<char>(va_word(ap)); scratch[0] = c; body = scratch; body_len = 1; sign_char = 0; break; }
        case 'd': case 'i': case 'D': {
            if (ch == 'D') flags |= 0x10;
            int64_t v;
            if (flags & 0x20) v = static_cast<int64_t>(va_dword(ap));
            else if (flags & 0x10) v = static_cast<int32_t>(va_word(ap));
            else if (flags & 0x40) v = static_cast<int16_t>(va_word(ap));
            else v = static_cast<int32_t>(va_word(ap));
            uint64_t u = static_cast<uint64_t>(v);
            if (v < 0) { sign_char = '-'; u = 0 - u; }
            if (precision >= 0) flags &= ~0x80u;
            if (!(u == 0 && precision == 0)) { do { *--p = static_cast<char>('0' + u % 10); u /= 10; } while (u != 0); }
            body = p; body_len = static_cast<int>(end - p); break; }
        case 'u': case 'U': case 'o': case 'O': case 'x': case 'X': {
            if (ch == 'U' || ch == 'O') flags |= 0x10;
            uint64_t u;
            if (flags & 0x20) u = va_dword(ap); else if (flags & 0x40) u = static_cast<uint16_t>(va_word(ap)); else u = va_word(ap);
            const uint32_t base = (ch == 'u' || ch == 'U') ? 10 : (ch == 'o' || ch == 'O') ? 8 : 16;
            digit_table = (ch == 'X') ? reinterpret_cast<const char *>(0x80096E24u) : reinterpret_cast<const char *>(0x80096E08u);    // "0123456789ABCDEF" / lower case
            if ((flags & 1) && u != 0 && base == 16) flags |= 2;
            sign_char = 0;
            if (precision >= 0) flags &= ~0x80u;
            if (!(u == 0 && precision == 0)) { do { *--p = digit_table[u % base]; u /= base; } while (u != 0); }
            if ((flags & 1) && base == 8 && *p != '0') *--p = '0';
            body = p; body_len = static_cast<int>(end - p); break; }
        case 'p': { const uint32_t v = va_word(ap); digit_table = reinterpret_cast<const char *>(0x80096E08u); flags |= 2; sign_char = 0; ch = 'x'; uint32_t u = v;
            do { *--p = digit_table[u & 15]; u >>= 4; } while (u != 0); body = p; body_len = static_cast<int>(end - p); break; }
        case 's': {
            const char *s = reinterpret_cast<const char *>(va_word(ap));
            if (s == nullptr) s = reinterpret_cast<const char *>(0x80096E1Cu);        // "(null)"
            if (precision >= 0) {
                const char *z = reinterpret_cast<const char *(*)(const char *, int, int)>(0x80086A68u)(s, 0, precision);   // memchr
                body_len = z ? static_cast<int>(z - s) : precision; if (body_len > precision) body_len = precision;
            } else body_len = reinterpret_cast<int (*)(const char *)>(0x80082B58u)(s);                                        // strlen
            body = s; sign_char = 0; break; }
        case 'n': {
            if (flags & 0x20) { int64_t *q = reinterpret_cast<int64_t *>(va_word(ap)); *q = total; }
            else if (flags & 0x10) { *reinterpret_cast<int32_t *>(va_word(ap)) = total; }
            else if (flags & 0x40) { *reinterpret_cast<int16_t *>(va_word(ap)) = static_cast<int16_t>(total); }
            else { *reinterpret_cast<int32_t *>(va_word(ap)) = total; }
            done_arg = true; break; }
        case 'e': case 'E': case 'f': case 'F': case 'g': case 'G': {
            if (precision == -1) precision = 6;
            const double v = va_double(ap);
            int fmt = ch;
            if (ch == 'g' || ch == 'G') {                                             // choose %e or %f by magnitude
                double mag = (v == 0.0) ? reinterpret_cast<double (*)(void)>(0)() : 0.0; (void)mag;
                fmt = (ch == 'G') ? 'E' : 'e';
            }
            body = reinterpret_cast<const char *(*)(double, int, int, int, char *)>(0x80082F68u)(v, precision, fmt, (flags & 1) ? 0 : 1, &sign_char);
            body_len = reinterpret_cast<int (*)(const char *)>(0x80082B58u)(body);
            break; }
        default:
            if (ch == 0) goto finished;                                              // lone '%' at the end of the format
            scratch[0] = static_cast<char>(ch); body = scratch; body_len = 1; sign_char = 0; break;
        }
        if (done_arg) continue;

        // ----- padding and output -----
        int field = body_len;                                                         // r25 starts as the body length
        if (precision > body_len && (ch != 's' && ch != 'c')) field = precision;      // numeric precision pads with zeros
        if (sign_char) field += 1; else if (flags & 2) field += 2;
        const int zeros = (precision > body_len && (ch != 's' && ch != 'c')) ? precision - body_len : 0;
        const int trailing = (flags & 4) ? width - field : 0;
        if (!(flags & 0x84) && width > field) pad(file, 0x80096DE8u, width - field);   // right justify with spaces
        if (sign_char) put(file, &sign_char, 1);
        else if (flags & 2) { const uint16_t pfx = static_cast<uint16_t>(0x3000u | (ch & 0xFF)); put(file, &pfx, 2); }
        if ((flags & 0x84) == 0x80 && width > field) pad(file, 0x80096DF8u, width - field);   // zero padding after the sign
        if (zeros > 0) pad(file, 0x80096DF8u, zeros);
        if (body_len > 0) put(file, body, body_len);
        if (trailing > 0) pad(file, 0x80096DE8u, trailing);
        total += (field > width) ? field : width;
    }
finished:
    if (!(file->mode & 0x200)) file_write(file, nullptr, 0, 1);                        // flush
    return total;
}
}
