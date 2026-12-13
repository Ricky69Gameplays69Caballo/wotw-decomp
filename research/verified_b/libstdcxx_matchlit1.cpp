// libstdc++ (GCC 2.95) num_get literal matcher (0x800EC96C, used for "true" / "false"): on local copies of the
// istreambuf_iterators, consume input while it equals the characters of [s, s_end); return {advanced begin (8 bytes),
// whether the whole literal matched} through ret.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*VFn0)(uint32_t self);

extern "C" {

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

uint32_t func_800EC96C(uint32_t ret, uint32_t begp, uint32_t endp, uint32_t s, uint32_t s_end) {
    volatile uint32_t b[2], e[2];
    b[0] = W(begp);
    b[1] = W(begp + 4);
    e[0] = W(endp);
    e[1] = W(endp + 4);
    uint32_t bi = (uint32_t)b, ei = (uint32_t)e;
    for (;;) {
        peek(bi);
        peek(ei);
        if (B(bi + 5) == B(ei + 5))
            break;
        if (B(bi + 6) == 0)
            load(bi, b[0]);
        if (B(bi + 4) != B(s))
            break;
        uint32_t sb = b[0];
        uint32_t g = W(sb);
        int32_t n = (int32_t)W(g + 4);
        if (n > 0) {
            W(g + 4) = (uint32_t)(n - 1);
            W(g + 0x14) = W(g + 0x14) - 1;
            W(g) = W(g) + 1;
        } else {
            uint32_t vt = W(sb + 0xD0);
            ((VFn0)W(vt + 0x4C))(sb + SH(vt + 0x48));
        }
        s++;
        B(bi + 6) = 0;
    }
    W(ret + 8) = s == s_end;
    W(ret) = b[0];
    W(ret + 4) = b[1];
    return ret;
}
}
