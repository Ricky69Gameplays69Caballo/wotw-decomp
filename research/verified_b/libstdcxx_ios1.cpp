// GNU libstdc++ (GCC 2.95) ios_base pieces: 0x800D6630 an exception-class destructor (resets the vtable 0x80191FF8,
// then the base class destructor 0x800ACD40), 0x800D6718 ios_base::_M_call_callbacks (runs the registered
// {fn, index} callbacks at +0x20, count +0x28, newest first), 0x800D6780 the failure report (fputs of the message
// at 0x800FA428 to stderr = _impure_ptr->_stderr, SDA -0x7ED4).
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

typedef void (*CallbackFn)(uint32_t event, uint32_t ios, uint32_t index);

extern "C" {
void func_800ACD40(uint32_t self, uint32_t flags);    // base exception destructor
int func_800E1EB8(uint32_t s, uint32_t f);            // fputs

void func_800D6630(uint32_t self, uint32_t flags) {
    W(self) = 0x80191FF8u;
    func_800ACD40(self, flags);
}

void func_800D6718(uint32_t self, uint32_t event) {   // ios_base::_M_call_callbacks
    for (uint32_t i = W(self + 0x28); i != 0; i--) {
        uint32_t e = W(self + 0x20) + i * 8;
        ((CallbackFn)W(e - 8))(event, self, W(e - 4));
    }
}

void func_800D6780(void) {   // report an ios_base failure on stderr
    func_800E1EB8(0x800FA428u, W(SDA(0x7ED4) + 0xC));
}
}
