// GNU libstdc++ basic_filebuf<char> switch into read mode (0x800D4A68), layout as in libstdcxx_filebuf1.cpp: needs an
// open file opened for input and no write / eof state; allocates default buffers on demand and resets the get pointers
// to the internal buffer.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
int func_800D4A34(uint32_t self);   // allocate default-size buffers

int func_800D4A68(uint32_t self) {   // enter read mode
    if (B(self + 0xD4 + 0xC) && (W(self + 0xD4 + 8) & 8) && !(W(self + 0xE8) & 0xFFFF0000u)) {
        if (W(self + 0xEC) != 0 || func_800D4A34(self)) {
            uint32_t ib = W(self + 0xF4);
            uint32_t e = W(self + 0x104);
            B(self + 0xE7) = 1;
            W(self + 0x100) = ib;
            W(self + 0x108) = e;
            W(self + 0xFC) = ib;
            return 1;
        }
    }
    return 0;
}
}
