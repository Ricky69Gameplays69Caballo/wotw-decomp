// Dolphin DebuggerDriver.c EXI2 primitives: DBGRead (0x800AC670), DBGEXIImm (0x800AC7F8).
#include <stdint.h>
extern "C" {

int func_800AC7F8(void *buf, int32_t len, uint32_t mode);  // DBGEXIImm

#define EXI2_CPR (*(volatile uint32_t *)0xCC006828u)
#define EXI2_CR (*(volatile uint32_t *)0xCC006834u)
#define EXI2_DATA (*(volatile uint32_t *)0xCC006838u)

int DBGRead(uint32_t count, uint32_t *buffer, int32_t size) {
    int err = 0;
    uint32_t *p = buffer;
    uint32_t cmd;
    uint32_t v;

    EXI2_CPR = (EXI2_CPR & 0x405) | 0xC0;                  // select
    cmd = ((count << 8) & 0x01FFFC00) | 0x20000000;        // read command for word address count
    err |= !func_800AC7F8(&cmd, 4, 1);
    while (EXI2_CR & 1) ;
    while (size != 0) {
        err |= !func_800AC7F8(&v, 4, 0);
        while (EXI2_CR & 1) ;
        *p++ = v;
        size -= 4;
        if (size < 0) size = 0;
    }
    EXI2_CPR = EXI2_CPR & 0x405;                           // deselect
    return !err;
}

int DBGEXIImm(uint8_t *buf, int32_t len, uint32_t write) {
    uint32_t data;
    int32_t i;

    if (write) {
        data = 0;
        for (i = 0; i < len; i++) data |= buf[i] << ((3 - i) * 8);
        EXI2_DATA = data;
    }
    EXI2_CR = (write << 2) | 1 | ((len - 1) << 4);
    while (EXI2_CR & 1) ;
    if (!write) {
        data = EXI2_DATA;
        for (i = 0; i < len; i++) *buf++ = (uint8_t)(data >> ((3 - i) * 8));
    }
    return 1;
}
}
