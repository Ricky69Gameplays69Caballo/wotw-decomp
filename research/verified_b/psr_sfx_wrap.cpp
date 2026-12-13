// PSR effect spawn wrapper (0x800BAAA4): calls the full spawn (0x800BA8A4) with a zero third argument, passing the
// remaining arguments one position later (the last one on the stack).
#include <stdint.h>

extern "C" int func_800BA8A4(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f, uint32_t g,
                             uint32_t h, uint32_t i);

extern "C" int func_800BAAA4(uint32_t a, uint32_t b, uint32_t d, uint32_t e, uint32_t f, uint32_t g, uint32_t h,
                             uint32_t i) {
    return func_800BA8A4(a, b, 0, d, e, f, g, h, i);
}
