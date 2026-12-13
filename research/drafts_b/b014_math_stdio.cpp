// UNVERIFIED draft. MSL math / stdio leaves: func_800811DC (atanf), cosf (0x800813EC), sinf (0x800814EC), sprintf (0x800825F8).
// Small-data constants are addressed relative to r13 (0x802613A0 in this build); offsets are noted instead of invented names.
#include "H_common.h"
extern "C" {

static inline uint32_t bits(float f) { union { float f; uint32_t u; } v; v.f = f; return v.u; }
static inline float sdata_f(int32_t offset_from_r13) { return *reinterpret_cast<volatile float *>(0x802613A0u + offset_from_r13); }

// ---- func_800811DC : float atan(x)  (fdlibm s_atanf)
//   atanhi[4] at r13-0x7400, atanlo[4] at r13-0x73F0, aT[11] at r13-0x73E0.. (descending: aT[0] at -0x73E0), pi/2 (hi, lo) at -0x73F4/-0x73E4,
//   interval constants at -0x7FD0 (huge), -0x7FCC (1.0), -0x7FC8 (2.0), -0x7FC4 (1.5), -0x7FC0 (-1.0)
float func_800811DC(float x) {
    const uint32_t hx = bits(x);
    const uint32_t ix = hx & 0x7FFFFFFFu;
    int id;
    float xr = x;
    if (ix >= 0x50800000u) {                                  // |x| >= 2^34
        if (ix > 0x7F800000u) return x + x;                   // NaN
        return (static_cast<int32_t>(hx) > 0) ? sdata_f(-0x73F4) + sdata_f(-0x73E4)       //  atanhi[3] + atanlo[3]
                                              : -sdata_f(-0x73F4) - sdata_f(-0x73E4);
    }
    if (ix < 0x3EE00000u) {                                    // |x| < 0.4375
        if (ix < 0x31000000u) {                                // |x| < 2^-29
            if (sdata_f(-0x7FD0) + x > sdata_f(-0x7FCC)) return x;   // raise inexact, return x
        }
        id = -1;
    } else {
        xr = fabsf_(x);
        if (ix < 0x3F980000u) {                                // |x| < 1.1875
            if (ix < 0x3F300000u) { id = 0; xr = (xr + xr - sdata_f(-0x7FCC)) / (xr + sdata_f(-0x7FC8)); }   // 7/16 <= |x| < 11/16
            else                  { id = 1; xr = (xr - sdata_f(-0x7FCC)) / (xr + sdata_f(-0x7FCC)); }          // 11/16 <= |x| < 19/16
        } else if (ix < 0x401C0000u) {                         // |x| < 2.4375
            id = 2; xr = (xr - sdata_f(-0x7FC4)) / (xr * sdata_f(-0x7FC4) + sdata_f(-0x7FCC));
        } else {
            id = 3; xr = sdata_f(-0x7FC0) / xr;                // -1/|x|
        }
    }
    const float z = xr * xr, w = z * z;
    // NOTE: the exact pairing of coefficients below is an approximation of the fused sequence at 0x80081330..0x80081390 (aT[0..10] and the
    // intermediate offsets -0x73E0..-0x73B8 must be re-read from the assembly when this draft is verified).
    // aT[0..10] evaluated as two interleaved polynomials (even/odd terms) with fused multiply-adds, exactly as in the source
    const float s1 = z * (sdata_f(-0x73E0) + w * (sdata_f(-0x73D8) + w * (sdata_f(-0x73D0) + w * (sdata_f(-0x73C8) + w * (sdata_f(-0x73C0) + w * 0.0f)))));
    const float s2 = w * (sdata_f(-0x73DC) + w * (sdata_f(-0x73D4) + w * (sdata_f(-0x73CC) + w * (sdata_f(-0x73C4) + w * sdata_f(-0x73BC)))));
    if (id < 0) return xr - xr * (s1 + s2);
    const float atanhi = sdata_f(-0x7400 + 4 * id), atanlo = sdata_f(-0x73F0 + 4 * id);
    const float r = atanhi - ((xr * (s1 + s2) - atanlo) - xr);
    return static_cast<int32_t>(hx) < 0 ? -r : r;
}

// ---- cosf (0x800813EC): argument reduction by func_80081760 (__ieee754_rem_pio2f, writes y[0], y[1], returns n)
float cosf(float x) {
    float y[2];
    const uint32_t ix = bits(x) & 0x7FFFFFFFu;
    if (ix <= 0x3F490FD8u) return func_800815C8(x, sdata_f(-0x7FBC));          // |x| <= pi/4 : __kernel_cos(x, 0)
    if (ix > 0x7F7FFFFFu) return x - x;                                         // Inf or NaN
    const uint32_t n = func_80081760(x, y) & 3u;
    switch (n) {
    case 0:  return func_800815C8(y[0], y[1]);                                  // cos
    case 1:  return -func_800816B4(y[0], y[1], 1);                              // -sin
    case 2:  return -func_800815C8(y[0], y[1]);                                 // -cos
    default: return func_800816B4(y[0], y[1], 1);                               // sin
    }
}

// ---- sinf (0x800814EC)
float sinf(float x) {
    float y[2];
    const uint32_t ix = bits(x) & 0x7FFFFFFFu;
    if (ix <= 0x3F490FD8u) return func_800816B4(x, sdata_f(-0x7FB8), 0);        // |x| <= pi/4 : __kernel_sin(x, 0, 0)
    if (ix > 0x7F7FFFFFu) return x - x;
    const uint32_t n = func_80081760(x, y) & 3u;
    switch (n) {
    case 0:  return func_800816B4(y[0], y[1], 1);                               // sin
    case 1:  return func_800815C8(y[0], y[1]);                                  // cos
    case 2:  return -func_800816B4(y[0], y[1], 1);                              // -sin
    default: return -func_800815C8(y[0], y[1]);                                 // -cos
    }
}

// ---- sprintf (0x800825F8): varargs wrapper around the formatter at 0x80083524
//   Builds a va_list (gpr count 0x02 -> first vararg is register 2... the prologue stores r5..r10 and, when cr1.eq is clear, f1..f8), a
//   string "file" record {buffer, mode=0x208, limit=0x7FFFFFFF} and calls __pformatter, then NUL-terminates.
int sprintf(char *buffer, const char *format, ...) {
    struct StringFile { char *position; uint32_t reserved; uint16_t mode; uint16_t pad; char *buffer; uint32_t limit; uint32_t count; };
    StringFile file;
    file.position = buffer; file.buffer = buffer; file.mode = 0x0208; file.limit = 0x7FFFFFFFu; file.count = 0x7FFFFFFFu;
    // va_list is {gpr=2, fpr=0x200 pair (0x02000000), overflow = caller frame + 0x100, reg save = local save area}
    const int written = pformatter(&file, format, va_list_tag);
    *file.position = '\0';
    return written;
}
}
