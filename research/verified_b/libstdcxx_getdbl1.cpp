// libstdc++ (GCC 2.95) digit reader into a double over a char range (0x800ED700): *pp advances to *endp while
// characters are digits of the base (table 0x800FAAE4) or, with a grouping string, the thousands separator (group sizes
// in a stack buffer). value = base * value + digit (fused, fmadd); overflow when value exceeds the bound
// 0x800FA3C0 / base or stops increasing, storing the bound itself; otherwise the value, negated when asked. Returns 1
// when digits were read without overflow and the grouping verifies (0x800DC5E8).
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define D(a) (*(volatile double *)(uint32_t)(a))
#define DIGITS 0x800FAAE4u

extern "C" {
int func_800DC5E8(uint32_t gb, uint32_t ge, uint32_t pb, uint32_t pe);

static inline double fmadd(double a, double b, double c) {
    double r;
    __asm__("fmadd %0,%1,%2,%3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

int func_800ED700(uint32_t pp, uint32_t endp, int32_t base, uint32_t out, int32_t digits, int neg, int32_t sep, uint32_t grouping) {
    double bound = D(0x800FA3C0u);
    double limit = bound / (double)base;
    int grouped = W(grouping) != W(grouping + 4);
    int overflow = 0;
    uint8_t group = 0;
    double value = D(0x800FA3B8u);
    double zero = value;
    volatile uint8_t groups[0x40];
    volatile uint8_t *gp = groups;
    if (W(pp) != W(endp)) {
        do {
            int32_t c = (int8_t)B(W(pp));
            if (grouped && c == sep) {
                *gp++ = group;
                group = 0;
            } else {
                int32_t d = (uint32_t)c <= 0x7F ? B(DIGITS + c) : 0xFF;
                if (d >= base)
                    break;
                digits++;
                group++;
                if (value > limit) {
                    overflow = 1;
                } else {
                    double nv = fmadd((double)base, value, (double)d);
                    if (value != zero)
                        overflow = overflow != 0 || !(nv > value);
                    value = nv;
                }
            }
            W(pp) = W(pp) + 1;
        } while (W(pp) != W(endp));
    }
    if (grouped && gp != groups)
        *gp++ = group;
    if (digits > 0) {
        if (overflow) {
            D(out) = D(0x800FA3C0u);
        } else {
            D(out) = value;
            if (neg)
                D(out) = -value;
        }
    }
    int ok = 0;
    if (digits > 0 && !overflow) {
        if (!grouped || func_800DC5E8((uint32_t)groups, (uint32_t)gp, W(grouping), W(grouping + 4)))
            ok = 1;
    }
    return ok;
}
}
