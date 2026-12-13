// UNVERIFIED draft. exit (0x8008272C, 128 B) and func_80082F68 (0x80082F68, 1256 B: MSL double-to-text conversion used by the printf core).
#include "H_common.h"
extern "C" {

// small-data base used for `lwz r9, -0x7ED4(r13)` : pointer to the MSL global state
#define MSL_GLOBALS U32(0x802613A0u - 0x7ED4u)

// ---- exit(status)
// Walks the atexit chain (linked blocks: [0] = next block, [4] = count, [8 + 4*i] = function pointers, called last-registered first),
// then calls the optional global "terminate" hook at globals+0x3C and finally __exit_process(status) (0x800871EC).
void exit(int status) {
    uint32_t block = U32(MSL_GLOBALS + 0x148u);
    while (block != 0) {
        int32_t count = static_cast<int32_t>(U32(block + 4u));
        for (int32_t i = count - 1; i >= 0; --i)
            reinterpret_cast<void (*)(void)>(U32(block + 8u + 4u * static_cast<uint32_t>(i)))();
        block = U32(block);
    }
    const uint32_t hook = U32(MSL_GLOBALS + 0x3Cu);
    if (hook != 0) reinterpret_cast<void (*)(void)>(hook)();
    reinterpret_cast<void (*)(int)>(0x800871ECu)(status);
}

// ---- func_80082F68 : char *double2str(double value, int ndigits, int format, int flags, ...)
//   registers: f1 = value, r3 = ndigits (r26), r4 = format character ('f','e','g', r25), r5 = "strip trailing zeros" flag (cr2),
//   r6 = pointer receiving the sign character or NULL.  Result: pointer to the shared 0x801EDE0-ish text buffer at 0x801F0000-0x2BE0 = 0x801ED420.
//   Handles Inf/NaN, sign, decimal exponent normalisation, digit generation with rounding (via helper 0x80082E44), decimal point insertion
//   and the exponent suffix (via helper 0x80082EEC = int-to-text, base 10).
const char *func_80082F68(double value, int ndigits, int format, int strip_zeros, char *sign_out) {
    char *const text = reinterpret_cast<char *>(0x801ED420u);
    const uint64_t raw = *reinterpret_cast<uint64_t *>(&value);
    const uint32_t hi = static_cast<uint32_t>(raw >> 32), lo = static_cast<uint32_t>(raw);
    const uint32_t mant_hi = hi & 0xFFFFFu;
    const uint32_t exponent = (hi >> 20) & 0x7FFu;
    const bool sign = (hi >> 20 & 0x800u) != 0;
    if (exponent == 0x7FFu) {                                              // Inf or NaN
        if (mant_hi == 0 && lo == 0) {
            if (sign) { /* -inf */ *reinterpret_cast<uint32_t *>(text) = U32(0x80096DB0u); }   // "-INF" text from the rodata table at 0x80096DA8..
            else      { *reinterpret_cast<uint32_t *>(text) = U32(0x80096DA8u); text[4] = *reinterpret_cast<volatile char *>(0x80096DA8u + 4u); }
        } else {
            *reinterpret_cast<uint32_t *>(text) = U32(0x80096DB4u);       // "NAN"
        }
        return text;
    }
    int exp10 = 0;                                                         // r29 : digit count / decimal exponent accumulator (r30 later)
    char *out = text;
    int use_digits = 0;
    char *p;
    double v = value;
    if (v < 0.0) {                                                         // negative: emit '-' into sign_out or the text
        if (sign_out) { *sign_out = '-'; p = text; } else { text[0] = '-'; p = text + 1; }
        v = -v;
    } else p = text;
    out = p;
    // --- digit generation ---
    int digits = 0;
    if (v >= 1.0) {                                                        // integer part: use floor and repeated /10
        double ip = reinterpret_cast<double (*)(double)>(0x80085E38u)(v);   // floor
        double frac = v - ip;
        double ten = 10.0;
        while (ip >= 1.0 && digits <= 0xA2) {                              // digits low to high via fmod(ip, 10)
            const double d = reinterpret_cast<double (*)(double, double)>(0x80085FACu)(ip, ten);
            out[digits++] = static_cast<char>('0' + static_cast<int>(d));
            ip = (ip - d) / ten;
        }
        for (int a = 0, b = digits - 1; a < b; ++a, --b) { const char t = out[a]; out[a] = out[b]; out[b] = t; }   // reverse in place
        v = frac;
    }
    exp10 = digits;
    if (digits == 0) {
        if (format == 'f') { out[0] = '0'; digits = 1; }                   // "0"
        else if (v != 0.0) {                                               // normalise 0.xxx to [1,10): count leading zero digits
            while (v < 1.0e-3 /*rodata*/) { v *= 10.0; --exp10; }
            --exp10;
            if (v >= 1.0) { v /= 10.0; ++exp10; }
        }
    }
    int total = (exp10 < 0) ? ndigits : (format == 'f') ? ndigits + (exp10 > 0 ? exp10 : 1) : ndigits + 1;
    // fractional digits
    while (digits <= total) {
        v *= 10.0;
        const int d = static_cast<int>(v);
        v -= d;
        if (digits < total && v > 0.0) {}                                  // continue
        out[digits++] = static_cast<char>('0' + d);
        if (digits > total) break;
    }
    // rounding to `total` digits by the helper (returns 0 when the carry propagated out, ie. the text became "1000...")
    if (reinterpret_cast<int (*)(char *, int)>(0x80082E44u)(out, total + 1) == 0) {
        out[0] = '1';
        ++exp10;
        total = total;
    }
    // decimal point insertion (fixed notation) or after the first digit (exponent notation)
    int point = (format == 'f') ? ((exp10 > 0) ? exp10 : 1) : 1;
    if (ndigits != 0 || strip_zeros != 0) {
        for (int i = total; i > point; --i) out[i] = out[i - 1];
        out[point] = '.';
    }
    if (!strip_zeros) {
        // trim trailing zeros and a dangling '.'
        int end = total;
        while (end > 0 && out[end] == '0') --end;
        if (out[end] == '.') --end;
        total = end;
    }
    if (format != 'f') {                                                   // exponent suffix: e+XX / e-XX (at least two digits)
        ++total;
        out[total] = static_cast<char>(format);
        if (exp10 >= 0) { ++total; out[total] = '+'; if (exp10 != 0) --exp10; if (exp10 <= 9) { ++total; out[total] = '0'; } }
        else            { ++total; out[total] = '-'; if (exp10 > -10) { ++total; out[total] = '0'; } exp10 = -exp10; }
        ++total;
        reinterpret_cast<void (*)(int, char *, int)>(0x80082EECu)(exp10, out + total, 10);
    } else {
        out[total + 1] = '\0';
    }
    (void)use_digits; (void)lo; (void)ndigits;
    return text;
}
}
