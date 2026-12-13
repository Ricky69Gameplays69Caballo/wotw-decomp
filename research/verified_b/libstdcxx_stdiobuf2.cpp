// GNU libstdc++ (GCC 2.95) destructors of two stdio-buffer subclasses (0x800D7E24 vtable 0x80192118, 0x800D802C
// vtable 0x80192098): reset the vtable, then the stdio_filebuf destructor (0x800D7C40).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_800D7C40(uint32_t self, uint32_t flags);

void func_800D7E24(uint32_t self, uint32_t flags) {
    W(self + 0xD0) = 0x80192118u;
    func_800D7C40(self, flags);
}

void func_800D802C(uint32_t self, uint32_t flags) {
    W(self + 0xD0) = 0x80192098u;
    func_800D7C40(self, flags);
}
}
