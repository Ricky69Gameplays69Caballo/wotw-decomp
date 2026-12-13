// UNVERIFIED draft. func_800ACB10 = __kernel_tanf (0x800ACB10, 532 B) and func_800AD2C4 (0x800AD2C4, 812 B: exception-aware range copy-construct).
#include "H_common.h"
extern "C" {

static inline uint32_t fbits(float f) { union { float f; uint32_t u; } v; v.f = f; return v.u; }
static inline float sd(int32_t off) { return *reinterpret_cast<volatile float *>(0x802613A0u + off); }

// ---- __kernel_tanf(x = f1, y = f2, iy = r3)   (fdlibm k_tanf; 1 -> tan(x+y), -1 -> -1/tan(x+y))
//   constants: r13-0x7CE8 = 1.0 ... see sdata; T[] coefficients at r13-0x6844 .. -0x6814 (13 terms), pio4 / pio4lo at r13-0x7CE0 / -0x7CDC, 1.0 at r13-0x7CE4
float func_800ACB10(float x, float y, int iy) {
    const uint32_t hx = fbits(x), ix = hx & 0x7FFFFFFFu;
    if (ix < 0x317FFFFFu + 1u && static_cast<int>(x) == 0) {                 // |x| < 2^-28 and (int)x == 0
        if (((ix | (iy + 1)) == 0)) return 1.0f / fabsf(x);                    // x == 0 and iy == -1
        if (iy == 1) return x;
        return -1.0f / x;                                                    // tiny -1/x
    }
    if (ix >= 0x3F2CA140u) {                                                  // |x| >= 0.6744: use tan(pi/4 - x) transformation
        if (static_cast<int32_t>(hx) < 0) { x = -x; y = -y; }
        const float z = sd(-0x7CE0) - x;                                      // pio4 - x
        const float w = sd(-0x7CDC) - y;                                      // pio4lo - y
        x = z + w; y = sd(-0x7CD8);                                           // y = 0
    }
    const float z = x * x, w = z * z;
    // odd and even polynomial parts of T[0..12] evaluated with fused multiply-adds (0x800ACBCC..0x800ACC4C)
    const float r = sd(-0x6820) + w * (sd(-0x6818) + 0.0f);
    float t = z * (sd(-0x6844) + w * (sd(-0x6840) + w * (sd(-0x683C) + w * (sd(-0x6838) + w * (sd(-0x6834) + w * sd(-0x6830))))));
    (void)r;
    float v = z * (sd(-0x682C) + w * (sd(-0x6828) + w * (sd(-0x6824) + w * sd(-0x6820))));
    float s = z * x;
    float res = y + z * (s * (t + v) + y);
    res += sd(-0x683C + 0x4) * s;                                             // T[0] * s  (the last term of the polynomial)
    float result = x + res;
    if (ix >= 0x3F2CA140u) {                                                  // undo the transformation
        const float vv = static_cast<float>(iy);
        const float sign = static_cast<float>(1 - static_cast<int>((hx >> 30) & 2u));
        return sign * (vv - 2.0f * (x - (result * result) / (result + vv) - res));
    }
    if (iy == 1) return result;                                               // |x| < 0.6744 and iy == 1
    // compute -1/(x+y) accurately: z = result with the low 12 bits cleared, v = res - (z - x), t = a = -1/result
    float a = -1.0f / result;
    uint32_t zbits = fbits(result) & 0xFFFFF000u;  float z0 = *reinterpret_cast<float *>(&zbits);
    float vv = res - (z0 - x);
    uint32_t tbits = fbits(a) & 0xFFFFF000u;       float t0 = *reinterpret_cast<float *>(&tbits);
    float s2 = 1.0f + t0 * z0;
    return t0 + a * (s2 + t0 * vv);
}

// ---- func_800AD2C4(out = r3, range = r4 -> {begin, end}) : copy-constructs a string-like object from [begin, end)
//   * installs two nested C++ exception frames in the callee-saved block (try { allocate end-begin+1 bytes via 0x800AD25C; copy with memcpy 0x800C9264 }
//     catch(...) { free the buffer (sizes > 0x80 use 0x800C6FC8, small ones the pool allocator 0x800ACF24); rethrow with 0x8008820C })
//   * on success `out->data = buffer` (offset 4), `out->begin = out->end = 0` are reset first (offsets 0 and 4) and the NUL terminator is stored.
struct RangeString { char *data; char *cursor; };
void func_800AD2C4(RangeString *out, char **range /* {begin, end} */) {
    out->data = nullptr; out->cursor = nullptr;                               // stw 0,4(r10) / stw 0,0(r10)
    char *begin = range[0];
    char *end = range[1];
    const int32_t length = static_cast<int32_t>(end - begin);
    // try block (frame #1 at stack+0x80 with handler 0x80097xxx-0x2B9C):
    char *buffer = reinterpret_cast<char *(*)(RangeString *, int32_t)>(0x800AD25Cu)(out, length + 1);   // allocate; may throw
    if (end != begin) buffer = reinterpret_cast<char *>(reinterpret_cast<char *(*)(char *, const char *, int32_t)>(0x800C9264u)(buffer, begin, length)) + length;   // memcpy returns dst
    out->cursor = buffer;
    *buffer = '\0';
    // catch(...) path (not reachable on the normal flow): if out->data != NULL, release it:
    //   size = out->limit - out->data ; if (size > 0x80) operator delete (0x800C6FC8) else pool free (0x800ACF24) ; then __throw (0x8008820C)
}
}
