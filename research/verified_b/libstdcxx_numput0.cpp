// GNU libstdc++ (GCC 2.95) num_put helper (0x800DD7A8): format an integer backwards into a 0x40-byte stack buffer
// with __int_to_char-style 0x800E6CAC (flags and value passed straight through), then copy the digits to dst and
// return the end of the copied text.
#include <stdint.h>

extern "C" {
uint32_t func_800E6CAC(uint32_t bufend, uint32_t flags, uint32_t v, uint32_t a, uint32_t b);   // digits, backwards
uint32_t func_800C9264(uint32_t dst, uint32_t src, uint32_t n);                               // memmove

uint32_t func_800DD7A8(uint32_t dst, uint32_t flags, uint32_t v, uint32_t a, uint32_t b) {
    uint8_t buf[0x40];
    uint32_t end = (uint32_t)(buf + sizeof(buf));
    uint32_t p = func_800E6CAC(end, flags, v, a, b);
    if (end == p)
        return dst;
    uint32_t n = end - p;
    return func_800C9264(dst, p, n) + n;
}
}
