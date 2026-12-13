// Debugger EXI channel 2 helpers (0x8007FB08 / 0x8007FB1C): wait for the channel's transfer to finish, and read one
// byte by clocking out a zero word and returning the reply's top byte.
#include <stdint.h>

#define EXI2_CR (*(volatile uint32_t *)0xCC006834u)
#define EXI2_DATA (*(volatile uint32_t *)0xCC006838u)

extern "C" {
void func_8007FB08(void) {
    while (EXI2_CR & 1) {
    }
}

uint32_t func_8007FB1C(void) {
    EXI2_DATA = 0;
    EXI2_CR = 1;
    func_8007FB08();
    return EXI2_DATA >> 24;
}
}
