// Debugger EXI transfers on channel 2 (0xCC006828: CSR, +0xC control). Both select the debugger device at 32 MHz
// (keeping the interrupt-mask bits 0x405), wait for each immediate transfer (0x800AC7F8) to finish and deselect at
// the end. 0x800AC4E8 reads the 4-byte mailbox (command 0x4000), 0x800AC594 writes len bytes word by word to the
// debugger memory address (command 0xA0000000 | address bits). Both return whether every transfer succeeded.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define EXI2_CSR W(0xCC006828u)
#define EXI2_CR W(0xCC006834u)

extern "C" int func_800AC7F8(void *buf, int len, int mode);    // DBGEXIImm

extern "C" int func_800AC4E8(uint32_t *mailbox) {
    uint32_t cmd;
    int err;
    EXI2_CSR = (EXI2_CSR & 0x405) | 0xC0;
    cmd = 0x40000000;
    err = !func_800AC7F8(&cmd, 2, 1);
    while (EXI2_CR & 1)
        ;
    err |= !func_800AC7F8(mailbox, 4, 0);
    while (EXI2_CR & 1)
        ;
    EXI2_CSR = EXI2_CSR & 0x405;
    return !err;
}

extern "C" int func_800AC594(uint32_t addr, uint32_t *buf, int len) {
    uint32_t cmd, word;
    int err;
    cmd = ((addr << 8) & 0x01FFFC00u) | 0xA0000000u;
    EXI2_CSR = (EXI2_CSR & 0x405) | 0xC0;
    err = !func_800AC7F8(&cmd, 4, 1);
    while (EXI2_CR & 1)
        ;
    while (len != 0) {
        word = *buf++;
        err |= !func_800AC7F8(&word, 4, 1);
        while (EXI2_CR & 1)
            ;
        len -= 4;
        if (len < 0)
            len = 0;
    }
    EXI2_CSR = EXI2_CSR & 0x405;
    return !err;
}
