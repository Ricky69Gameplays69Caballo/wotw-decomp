// Debugger EXI on channel 2: 0x800AC74C reads the 4-byte debugger status (command 0x6000) the same way the mailbox
// read does (select at 32 MHz keeping mask bits 0x405, immediate transfers via 0x800AC7F8, wait, deselect) and
// returns whether both transfers succeeded.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define EXI2_CSR W(0xCC006828u)
#define EXI2_CR W(0xCC006834u)

extern "C" int func_800AC7F8(void *buf, int len, int mode);    // DBGEXIImm

extern "C" int func_800AC74C(uint32_t *status) {
    uint32_t cmd;
    int err;
    EXI2_CSR = (EXI2_CSR & 0x405) | 0xC0;
    cmd = 0x60000000;
    err = !func_800AC7F8(&cmd, 2, 1);
    while (EXI2_CR & 1)
        ;
    err |= !func_800AC7F8(status, 4, 0);
    while (EXI2_CR & 1)
        ;
    EXI2_CSR = EXI2_CSR & 0x405;
    return !err;
}
