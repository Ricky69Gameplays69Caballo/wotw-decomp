// Dolphin SDK ar.c (0x8009B6F0..0x8009B95C): ARRegisterDMACallback, ARStartDMA (programs the ARAM DMA registers
// 0xCC005020..0xCC00502A: main-memory address, ARAM address, direction bit 15 of the count high half, length),
// ARInit (interrupt handler, unmasked AR interrupt, the allocator stack / block count, refresh register, ARAM size
// probe __ARChecksize) and the ARAM DMA interrupt handler __ARHandler (acknowledges the interrupt and runs the
// callback under a cleared temporary OS context).
#include <stdint.h>

#define DSPH(off) (*(volatile uint16_t *)(0xCC005000u + (off)))
#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define __AR_Callback SDA(0x7718)

extern "C" {
int func_8008B060(void);
int func_8008B088(int level);
void func_80088F94(uint32_t version);           // OSRegisterVersion
void func_8008B0AC(int intr, uint32_t handler); // __OSSetInterruptHandler
void func_8008B4B0(uint32_t mask);              // __OSUnmaskInterrupts
void func_8009B960(void);                       // __ARChecksize
void func_8008A560(void *ctx);                  // OSClearContext
void func_8008A398(void *ctx);                  // OSSetCurrentContext

uint32_t func_8009B6F0(uint32_t cb) {   // ARRegisterDMACallback
    uint32_t old = __AR_Callback;
    int level = func_8008B060();
    __AR_Callback = cb;
    func_8008B088(level);
    return old;
}

void func_8009B734(uint32_t type, uint32_t mainmem, uint32_t aram, uint32_t length) {   // ARStartDMA
    int level = func_8008B060();
    DSPH(0x20) = (uint16_t)((DSPH(0x20) & 0xFC00) | (mainmem >> 16));
    DSPH(0x22) = (uint16_t)((DSPH(0x22) & 0x001F) | (mainmem & 0xFFFF));
    DSPH(0x24) = (uint16_t)((DSPH(0x24) & 0xFC00) | (aram >> 16));
    DSPH(0x26) = (uint16_t)((DSPH(0x26) & 0x001F) | (aram & 0xFFFF));
    DSPH(0x28) = (uint16_t)((DSPH(0x28) & 0x7FFF) | (type << 15));
    DSPH(0x28) = (uint16_t)((DSPH(0x28) & 0xFC00) | (length >> 16));
    DSPH(0x2A) = (uint16_t)((DSPH(0x2A) & 0x001F) | (length & 0xFFFF));
    func_8008B088(level);
}

uint32_t func_8009B824(uint32_t stack, uint32_t blocks) {   // ARInit
    if (SDA(0x76FC) == 1)
        return 0x4000;
    func_80088F94(SDA(0x7D80));
    int level = func_8008B060();
    __AR_Callback = 0;
    func_8008B0AC(6, 0x8009B8E8u);
    func_8008B4B0(0x02000000u);
    SDA(0x7704) = blocks;
    SDA(0x7708) = 0x4000;
    SDA(0x7700) = stack;
    uint16_t refresh = DSPH(0x1A);
    DSPH(0x1A) = (uint16_t)((refresh & 0xFF00) | (DSPH(0x1A) & 0xFF));
    func_8009B960();
    SDA(0x76FC) = 1;
    func_8008B088(level);
    return SDA(0x7708);
}

void func_8009B8E8(int intr, void *ctx) {   // __ARHandler
    uint8_t tmp[0x2C8];
    DSPH(0x0A) = (uint16_t)((DSPH(0x0A) & 0xFF77) | 0x20);
    func_8008A560(tmp);
    func_8008A398(tmp);
    void (*cb)(void) = (void (*)(void))__AR_Callback;
    if (cb)
        cb();
    func_8008A560(tmp);
    func_8008A398(ctx);
}
}
