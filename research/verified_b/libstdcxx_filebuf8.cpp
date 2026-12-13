// GNU libstdc++ basic_filebuf<char>::~basic_filebuf (0x800D568C): restore the filebuf vtable, close, free the buffers,
// then run the basic_streambuf destructor (0x800D725C) with the deleting flags.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_800D5550(uint32_t self);                   // close
void func_800D48C0(uint32_t self);                       // free buffers
void func_800D725C(uint32_t self, uint32_t flags);       // basic_streambuf<char>::~basic_streambuf

void func_800D568C(uint32_t self, uint32_t flags) {
    W(self + 0xD0) = 0x80191D28u;
    func_800D5550(self);
    func_800D48C0(self);
    func_800D725C(self, flags);
}
}
