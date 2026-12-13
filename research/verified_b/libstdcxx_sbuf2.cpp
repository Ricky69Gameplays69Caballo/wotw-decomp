// GNU libstdc++ (GCC 2.95) streambuf subclass constructor (0x800D7A58): basic_streambuf base with an external get
// record (put record its own), then vtable 0x80192198 and the extra member at +0xD4. The EH cleanup frame around the
// base construction is stack-only and unlinked before returning; only the normal path is expressed.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80088140(void);                                           // __get_eh_context
uint32_t func_800D72B0(uint32_t self, uint32_t grec, uint32_t prec);    // basic_streambuf ctor

uint32_t func_800D7A58(uint32_t self, uint32_t arg) {
    func_80088140();
    func_800D72B0(self, arg, 0);
    W(self + 0xD0) = 0x80192198u;
    W(self + 0xD4) = arg;
    return self;
}
}
