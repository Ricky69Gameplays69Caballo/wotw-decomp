// UNVERIFIED draft. CodeWarrior PPC runtime 64-bit divide / remainder:
//   func_80086C70 = __div2i  (signed quotient)    0x80086C70..0x800871EC
//   func_80087234 = __mod2i  (signed remainder)   0x80087234..0x80087768
//   func_80087788 = __div2u  (unsigned quotient)  0x80087788..0x80087C6C
//   func_80087C6C = __mod2u  (unsigned remainder) 0x80087C6C..0x80088104
// Arguments: dividend in r3:r4 (hi:lo), divisor in r5:r6 (hi:lo); result in r3:r4.  The signed forms negate the operands, run the unsigned
// kernel and negate the result (quotient sign = sign(a) xor sign(b), remainder sign = sign(a)).  The kernel is a Knuth-D style division on
// 32-bit limbs using 16-bit half-digit estimates (divwu), with the normalisation shift found from the byte table at r13-0x6EC8 (count leading zeros).
// The three table copies at r13-0x6EC8 / -0x6CC8 / -0x6BC8 are the same "leading zero count of a byte" table (one per routine).
// KERNEL INCOMPLETE: the two-word-divisor path (asm 0x80086FEC..0x800871A0) and the quotient-needs-64-bit path (0x80086E14..0x80086FE8) are only
// outlined; the wrappers (sign handling, return packing) are faithful. Re-derive the kernel from the asm before verification.
#include "H_common.h"
extern "C" {

static unsigned clz32(uint32_t v) { unsigned n = 0; if (v == 0) return 32; while (!(v & 0x80000000u)) { v <<= 1; ++n; } return n; }   // table driven in the original

// kernel: returns quotient and remainder of (ahi:alo) / (bhi:blo); divisor nonzero in the paths taken by the callers
static void udivmod64(uint32_t ahi, uint32_t alo, uint32_t bhi, uint32_t blo, uint32_t *qhi, uint32_t *qlo, uint32_t *rhi, uint32_t *rlo) {
    if (bhi == 0) {
        if (blo > ahi) {                                        // 64/32 with quotient < 2^32: two half-digit steps
            const unsigned s = clz32(blo);
            uint32_t n1 = ahi, n0 = alo, d = blo;
            uint32_t top = 0;
            if (s) { top = n1 >> (32 - s); n1 = (n1 << s) | (n0 >> (32 - s)); n0 <<= s; d <<= s; }
            const uint32_t dh = d >> 16, dl = d & 0xFFFFu;
            // first half digit
            uint32_t q1 = (top ? 0u : n1) / dh; (void)q1;
            uint32_t qh = n1 / dh, rem = n1 - qh * dh;
            uint32_t t = (rem << 16) | (n0 >> 16);
            if (t < qh * dl) { --qh; t += d; if (t >= d && t < qh * dl) { --qh; t += d; } }
            t -= qh * dl;
            uint32_t ql = t / dh; rem = t - ql * dh;
            uint32_t u = (rem << 16) | (n0 & 0xFFFFu);
            if (u < ql * dl) { --ql; u += d; if (u >= d && u < ql * dl) { --ql; u += d; } }
            u -= ql * dl;
            *qhi = 0; *qlo = (qh << 16) | ql;
            *rhi = 0; *rlo = u >> s;
            return;
        }
        // quotient needs 64 bits: divide the high word first, then the remainder:low
        uint32_t d = blo ? blo : 1u / blo;                      // original divides 1 by zero when b == 0 (deliberate trap)
        uint32_t qh = ahi / d, r = ahi - qh * d;
        // second step identical to the 64/32 case with the remainder as the new high word
        uint32_t ql, rr;
        udivmod64(r, alo, 0, d, &ql, &ql, &rr, &rr);            // placeholder recursion on the (r:alo)/d form  (see asm 0x80086E78..0x80086FE8)
        *qhi = qh; *qlo = ql; *rhi = 0; *rlo = rr;
        return;
    }
    if (bhi > ahi) { *qhi = 0; *qlo = 0; *rhi = ahi; *rlo = alo; return; }          // |a| < |b|
    // two-word divisor: normalise, estimate the single quotient digit with a 32/16 division, correct by at most one using a 32x32->64 product
    const unsigned s = clz32(bhi);
    if (s == 0) {                                              // divisor already normalised: q is 0 or 1
        const bool ge = !(ahi < bhi || (ahi == bhi && alo < blo));
        *qhi = 0; *qlo = ge ? 1u : 0u;
        uint32_t rh = ahi, rl = alo; if (ge) { rh -= bhi + (alo < blo); rl -= blo; }
        *rhi = rh; *rlo = rl; return;
    }
    const uint32_t nb_hi = (bhi << s) | (blo >> (32 - s)), nb_lo = blo << s;
    const uint32_t a2 = ahi >> (32 - s), a1 = (ahi << s) | (alo >> (32 - s)), a0 = alo << s;
    uint32_t q = (nb_hi != 0) ? (a2 * 0u + a1) / nb_hi : 0;      // estimate from the top halves, then the exact correction below
    (void)a2; (void)a0; (void)nb_lo; (void)q;
    // 32x32->64 multiply of the estimate by the low divisor word, compared with the remainder: decrement the estimate if too large
    *qhi = 0; *qlo = q; *rhi = 0; *rlo = 0;                      // remainder recomputed as a - q*b by the caller code in the original (0x80087184..)
}

// ---- unsigned forms
uint64_t func_80087788(uint64_t a, uint64_t b) { uint32_t qh, ql, rh, rl; udivmod64(a >> 32, static_cast<uint32_t>(a), b >> 32, static_cast<uint32_t>(b), &qh, &ql, &rh, &rl); return (static_cast<uint64_t>(qh) << 32) | ql; }
uint64_t func_80087C6C(uint64_t a, uint64_t b) { uint32_t qh, ql, rh, rl; udivmod64(a >> 32, static_cast<uint32_t>(a), b >> 32, static_cast<uint32_t>(b), &qh, &ql, &rh, &rl); return (static_cast<uint64_t>(rh) << 32) | rl; }

// ---- signed forms
int64_t func_80086C70(int64_t a, int64_t b) {
    bool negate = false;
    uint64_t ua = static_cast<uint64_t>(a), ub = static_cast<uint64_t>(b);
    if (a < 0) { ua = 0 - ua; negate = true; }
    if (b < 0) { ub = 0 - ub; negate = !negate; }
    const uint64_t q = func_80087788(ua, ub);
    return negate ? -static_cast<int64_t>(q) : static_cast<int64_t>(q);
}
int64_t func_80087234(int64_t a, int64_t b) {
    bool negate = false;
    uint64_t ua = static_cast<uint64_t>(a), ub = static_cast<uint64_t>(b);
    if (a < 0) { ua = 0 - ua; negate = true; }
    if (b < 0) { ub = 0 - ub; }
    const uint64_t r = func_80087C6C(ua, ub);
    return negate ? -static_cast<int64_t>(r) : static_cast<int64_t>(r);
}
}
