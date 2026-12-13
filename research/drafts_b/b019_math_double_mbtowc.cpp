// UNVERIFIED draft. MSL double math + locale leaves: floor (func_80085E38), fmod (func_80085FAC), log (func_80086308), mbtowc (func_8008674C).
// Constants are in the read-only double table around 0x80096F38..0x80096FD8; they are named by their fdlibm role, exact values must be re-read
// from the DOL when this draft is verified.
#include "H_common.h"
extern "C" {

static inline uint32_t hi32(double d) { union { double d; uint32_t w[2]; } u; u.d = d; return u.w[0]; }   // big-endian high word first
static inline uint32_t lo32(double d) { union { double d; uint32_t w[2]; } u; u.d = d; return u.w[1]; }
static inline double   mk(uint32_t hi, uint32_t lo) { union { double d; uint32_t w[2]; } u; u.w[0] = hi; u.w[1] = lo; return u.d; }

// ---- func_80085E38 : double floor(double x)  (fdlibm s_floor)    huge = 1e300 at 0x80096F40, 0.0 / -1.0 handling as in the source
double func_80085E38(double x) {
    int32_t i0 = static_cast<int32_t>(hi32(x)); uint32_t i1 = lo32(x);
    const int32_t j0 = ((i0 >> 20) & 0x7FF) - 0x3FF;
    const double huge = 1.0e300;
    if (j0 < 20) {
        if (j0 < 0) {                                          // |x| < 1
            if (huge + x > 0.0) {                              // raise inexact
                if (i0 >= 0) { i0 = 0; i1 = 0; }
                else if (((i0 & 0x7FFFFFFF) | i1) != 0) { i0 = static_cast<int32_t>(0xBFF00000); i1 = 0; }   // -1.0
            }
        } else {
            const uint32_t i = 0x000FFFFFu >> j0;
            if (((i0 & i) | i1) == 0) return x;                // x is integral
            if (huge + x > 0.0) {
                if (i0 < 0) i0 += 0x00100000 >> j0;
                i0 &= ~i; i1 = 0;
            }
        }
    } else if (j0 > 51) {
        if (j0 == 0x400) return x + x;                         // Inf or NaN
        return x;                                              // x is integral
    } else {
        const uint32_t i = 0xFFFFFFFFu >> (j0 - 20);
        if ((i1 & i) == 0) return x;
        if (huge + x > 0.0) {
            if (i0 < 0) {
                if (j0 == 20) i0 += 1;
                else { const uint32_t j = i1 + (1u << (52 - j0)); if (j < i1) i0 += 1; i1 = j; }
            }
            i1 &= ~i;
        }
    }
    return mk(static_cast<uint32_t>(i0), i1);
}

// ---- func_80085FAC : double fmod(double x, double y)  (fdlibm e_fmod, integer shift-subtract algorithm)
double func_80085FAC(double x, double y) {
    int32_t hx = static_cast<int32_t>(hi32(x)); uint32_t lx = lo32(x);
    int32_t hy = static_cast<int32_t>(hi32(y)); uint32_t ly = lo32(y);
    const int32_t sx = hx & 0x80000000;                         // sign of x
    hx ^= sx; hy &= 0x7FFFFFFF;
    if ((hy | ly) == 0 || hx >= 0x7FF00000 || ((hy | ((ly | (0u - ly)) >> 31)) > 0x7FF00000u))
        return (x * y) / (x * y);                               // y = 0, x not finite, y NaN
    if (hx <= hy) {
        if (hx < hy || lx < ly) return x;                       // |x| < |y|
        if (lx == ly) return mk(0, 0) * (sx < 0 ? -1.0 : 1.0);   // |x| = |y| : signed zero from table 0x80096F48
    }
    int32_t ix, iy;                                             // ix = ilogb(x), iy = ilogb(y)
    if (hx < 0x00100000) { ix = -1043; for (uint32_t i = lx; static_cast<int32_t>(i) > 0; i <<= 1) --ix; }
    else ix = (hx >> 20) - 1023;
    if (hy < 0x00100000) { iy = -1043; for (uint32_t i = ly; static_cast<int32_t>(i) > 0; i <<= 1) --iy; }
    else iy = (hy >> 20) - 1023;
    if (ix >= -1022) hx = 0x00100000 | (hx & 0x000FFFFF);
    else { const int n = -1022 - ix; if (n <= 31) { hx = (hx << n) | static_cast<int32_t>(lx >> (32 - n)); lx <<= n; } else { hx = static_cast<int32_t>(lx << (n - 32)); lx = 0; } }
    if (iy >= -1022) hy = 0x00100000 | (hy & 0x000FFFFF);
    else { const int n = -1022 - iy; if (n <= 31) { hy = (hy << n) | static_cast<int32_t>(ly >> (32 - n)); ly <<= n; } else { hy = static_cast<int32_t>(ly << (n - 32)); ly = 0; } }
    int32_t n = ix - iy;
    while (n--) {                                               // fix point fmod
        int32_t hz = hx - hy; uint32_t lz = lx - ly; if (lx < ly) --hz;
        if (hz < 0) { hx = hx + hx + static_cast<int32_t>(lx >> 31); lx += lx; }
        else { if ((hz | lz) == 0) return mk(0, 0); hx = hz + hz + static_cast<int32_t>(lz >> 31); lx = lz + lz; }
    }
    { int32_t hz = hx - hy; uint32_t lz = lx - ly; if (lx < ly) --hz; if (hz >= 0) { hx = hz; lx = lz; } }
    if ((hx | lx) == 0) return mk(0, 0);
    while (hx < 0x00100000) { hx = hx + hx + static_cast<int32_t>(lx >> 31); lx += lx; --iy; }   // normalise x
    if (iy >= -1022) { hx = (hx - 0x00100000) | ((iy + 1023) << 20); return mk(static_cast<uint32_t>(hx) | sx, lx); }
    const int shift = -1022 - iy;                                                                // subnormal result
    if (shift <= 20) { lx = (lx >> shift) | (static_cast<uint32_t>(hx) << (32 - shift)); hx >>= shift; }
    else if (shift <= 31) { lx = (static_cast<uint32_t>(hx) << (32 - shift)) | (lx >> shift); hx = sx; }
    else { lx = static_cast<uint32_t>(hx) >> (shift - 32); hx = sx; }
    return mk(static_cast<uint32_t>(hx) | sx, lx);
}

// ---- func_80086308 : double log(double x)  (fdlibm e_log; Lg1..Lg7 at 0x80096FA8..0x80096FD8, ln2_hi / ln2_lo at 0x80096F80 / 0x80096F88, two54 at 0x80096F68)
double func_80086308(double x) {
    int32_t hx = static_cast<int32_t>(hi32(x)); uint32_t lx = lo32(x);
    int32_t k = 0;
    if (hx < 0x00100000) {                                       // x < 2**-1022
        if (((hx & 0x7FFFFFFF) | lx) == 0) return -1.0 / 0.0;   // log(+-0) = -inf   (table 0x80096F58)
        if (hx < 0) return (x - x) / 0.0;                        // log(-#) = NaN
        k -= 54; x *= 1.8014398509481984e16;                     // subnormal: scale up by 2^54
        hx = static_cast<int32_t>(hi32(x));
    }
    if (hx >= 0x7FF00000) return x + x;
    k += (hx >> 20) - 1023;
    hx &= 0x000FFFFF;
    const int32_t i = (hx + 0x95F64) & 0x100000;                 // normalise x or x/2 to [sqrt(2)/2, sqrt(2)]
    x = mk(static_cast<uint32_t>(hx | (i ^ 0x3FF00000)), lo32(x));
    k += (i >> 20);
    const double f = x - 1.0;
    const double ln2_hi = 6.93147180369123816490e-01, ln2_lo = 1.90821492927058770002e-10;
    if ((0x000FFFFF & (2 + hx)) < 3) {                           // |f| < 2**-20
        if (f == 0.0) { if (k == 0) return 0.0; const double dk = k; return dk * ln2_hi + dk * ln2_lo; }
        const double R = f * f * (0.5 - 0.33333333333333333 * f);
        if (k == 0) return f - R;
        const double dk = k; return dk * ln2_hi - ((R - dk * ln2_lo) - f);
    }
    const double s = f / (2.0 + f);
    const double dk = k;
    const double z = s * s;
    const int32_t i2 = hx - 0x6147A;
    const double w = z * z;
    const int32_t j = 0x6B851 - hx;
    const double Lg1 = 6.666666666666735130e-01, Lg2 = 3.999999999940941908e-01, Lg3 = 2.857142874366239149e-01, Lg4 = 2.222219843214978396e-01,
                 Lg5 = 1.818357216161805012e-01, Lg6 = 1.531383769920937332e-01, Lg7 = 1.479819860511658591e-01;
    const double t1 = w * (Lg2 + w * (Lg4 + w * Lg6));
    const double t2 = z * (Lg1 + w * (Lg3 + w * (Lg5 + w * Lg7)));
    const double R = t2 + t1;
    if ((i2 | j) > 0) {
        const double hfsq = 0.5 * f * f;
        if (k == 0) return f - (hfsq - s * (hfsq + R));
        return dk * ln2_hi - ((hfsq - (s * (hfsq + R) + dk * ln2_lo)) - f);
    }
    if (k == 0) return f - s * (f - R);
    return dk * ln2_hi - ((s * (f - R) - dk * ln2_lo) - f);
}

// ---- func_8008674C : int mbtowc-like decoder.  (r3 = locale record, r4 = wchar_t *out (NULL uses a local), r5 = bytes, r6 = max length, r7 = shift state *)
//   locale+0x34 holds the encoding name string; the string is compared (func_80082A2C) with the names at 0x8009701C, 0x80097024 and 0x8009702C.
//   Returns: byte count (1 or 2) / 0 for a NUL character / -1 for an invalid sequence.
int func_8008674C(uint8_t *locale, uint32_t *out_wchar, const uint8_t *s, uint32_t n, uint32_t *state) {
    uint32_t scratch;
    if (out_wchar == nullptr) out_wchar = &scratch;
    if (s != nullptr && n == 0) return -1;
    const char *encoding = *reinterpret_cast<const char **>(locale + 0x34);
    typedef int (*StrCmp)(const char *, const char *);
    const StrCmp cmp = reinterpret_cast<StrCmp>(0x80082A2Cu);
    if (encoding != nullptr && reinterpret_cast<uint32_t (*)(const char *)>(0x80082B58u)(encoding) > 1) {
        if (cmp(encoding, reinterpret_cast<const char *>(0x8009701Cu)) == 0) {               // Shift-JIS: lead 0x81-0x9F / 0xE0-0xEF
            if (s == nullptr) return 0;
            const uint8_t c = s[0];
            if (!((c >= 0x81 && c <= 0x9F) || (c >= 0xE0 && c <= 0xEF))) goto single_byte;
            if (n <= 1) return -1;
            const uint8_t d = s[1];
            if (!((d >= 0x40 && d <= 0x7E) || (d >= 0x80 && d <= 0xFC))) return -1;
            *out_wchar = (static_cast<uint32_t>(c) << 8) + d; return 2;
        }
        if (cmp(encoding, reinterpret_cast<const char *>(0x80097024u)) == 0) {               // EUC-JP: both bytes 0xA1-0xFE
            if (s == nullptr) return 0;
            const uint8_t c = s[0];
            if (c < 0xA1 || c > 0xFE) goto single_byte;
            if (n <= 1) return -1;
            const uint8_t d = s[1];
            if (d < 0xA1 || d > 0xFE) return -1;
            *out_wchar = (static_cast<uint32_t>(c) << 8) + d; return 2;
        }
        if (cmp(encoding, reinterpret_cast<const char *>(0x8009702Cu)) == 0) {               // table driven DBCS (state machine in the 0x802xxxx tables)
            if (s == nullptr) { *state = 0; return 1; }
            // walks the transition tables at 0x801F41E4 (next state) / 0x801F4034 (action), see the dispatch at 0x800868C8..0x80086A10:
            // actions: 0 reset+store single, 1 single byte, 2 lead byte of a pair, 3 skip, 4 etc.; result is 1 or 2 bytes, or -1
            return decode_dbcs_state_machine(locale, out_wchar, s, n, state);
        }
    }
single_byte:
    if (s == nullptr) return 0;
    *out_wchar = s[0];
    return s[0] != 0 ? 1 : 0;
}
}
