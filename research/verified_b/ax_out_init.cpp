// Dolphin AX AXOut.c: __AXOutInit (0x800CB544, func_800CB544). Clears and flushes the output buffers, boots the AX DSP task,
// registers the AI DMA callback, builds the first command list and starts AI DMA (triple-buffered in mode 1).
#include <stdint.h>
extern "C" {

void func_80089D20(void *addr, uint32_t len);   // DCFlushRange
void func_800CB478(void);                       // __AXOutInitDSP
void func_8009AA4C(void *cb);                   // AIRegisterDMACallback
void func_800CAA88(uint32_t out, uint32_t surround);
void func_8009AA90(void *buf, uint32_t len);    // AIInitDMA
void func_8009AB18(void);                       // AIStartDMA

#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define OUTBASE ((uint8_t *)0x8022D2A0u)

void func_800CB544(uint32_t mode) {
    uint32_t *p;
    int i;

    SDA(0x7588) = 0;
    SDA(0x7584) = 0;
    SDA(0x7558) = mode;
    SDA(0x7564) = 0;
    p = (uint32_t *)OUTBASE;
    for (i = 0; i < 0x780 / 4; i++) p[i] = 0;
    func_80089D20(OUTBASE, 0x780);
    p = (uint32_t *)(OUTBASE + 0x780);
    for (i = 0; i < 0x280 / 4; i++) p[i] = 0;
    func_80089D20(OUTBASE + 0x780, 0x280);
    func_800CB478();
    func_8009AA4C((void *)0x800CB32Cu);
    if (SDA(0x7558) == 1) func_800CAA88((uint32_t)(OUTBASE + 0x780), (uint32_t)(OUTBASE + 0x500));
    else func_800CAA88((uint32_t)(OUTBASE + 0x780), (uint32_t)(OUTBASE + 0x280));
    SDA(0x7580) = 1;
    SDA(0x7570) = 0;
    if (SDA(0x7558) == 1) {
        func_8009AA90(OUTBASE + SDA(0x7584) * 0x280, 0x280);
        SDA(0x7584) = SDA(0x7584) + 1;
        SDA(0x7584) = SDA(0x7584) & 1;
    } else {
        func_8009AA90(OUTBASE + SDA(0x7588) * 0x280, 0x280);
    }
    func_8009AB18();
}
}
